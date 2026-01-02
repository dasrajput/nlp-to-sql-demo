"""
NLP to SQL Demo - Travel Domain
Converts natural language queries to SQL using Sentence Transformers
"""

from sentence_transformers import SentenceTransformer, util
import sqlite3
import json
import re
from datetime import datetime
import pandas as pd

class NLPtoSQLDemo:
    def __init__(self, db_path='travel_demo.db', config_path='templates_config.json'):
        """Initialize the demo with database and configuration"""
        print("🚀 Initializing NLP to SQL Demo...")
        print("="*80)

        # Load sentence transformer model
        print("📥 Loading sentence-transformers model (all-mpnet-base-v2)...")
        self.model = SentenceTransformer('sentence-transformers/all-mpnet-base-v2')
        print("✅ Model loaded successfully!\n")

        # Load templates configuration
        with open(config_path, 'r') as f:
            self.config = json.load(f)

        # Extract templates
        self.templates = self.config['templates']
        self.template_texts = [t['template'] for t in self.templates]

        # Encode all templates once (this is the key optimization!)
        print("🔄 Encoding predefined templates...")
        self.template_embeddings = self.model.encode(self.template_texts, convert_to_tensor=True)
        print(f"✅ Encoded {len(self.template_texts)} templates\n")

        # Database connection
        self.db_path = db_path

        print("="*80)
        print("✅ System ready! You can now enter natural language queries.\n")

    def find_best_template(self, user_query):
        """Find the best matching template for user query"""
        # Encode user query
        query_embedding = self.model.encode(user_query, convert_to_tensor=True)

        # Calculate cosine similarity with all templates
        similarities = util.cos_sim(query_embedding, self.template_embeddings)[0]

        # Get best match
        best_idx = similarities.argmax().item()
        best_score = similarities[best_idx].item()

        return self.templates[best_idx], best_score, similarities.cpu().numpy()

    def extract_placeholders(self, user_query, template):
        """Extract placeholder values from user query"""
        placeholders = {}
        query_lower = user_query.lower()

        # Extract airline
        if 'AIRLINE' in template['placeholders']:
            for airline in self.config['domain_values']['airlines']:
                if airline.lower() in query_lower:
                    placeholders['airline'] = airline
                    break

        # Extract cities (source and destination)
        cities_found = []
        for city in self.config['domain_values']['cities']:
            if city.lower() in query_lower:
                cities_found.append(city)

        # Try to determine which is source and which is destination
        if 'SOURCE' in template['placeholders'] and len(cities_found) >= 1:
            # Look for "from" keyword
            from_match = re.search(r'from\s+(\w+)', query_lower)
            if from_match and from_match.group(1).title() in cities_found:
                placeholders['source'] = from_match.group(1).title()
            elif len(cities_found) >= 2:
                placeholders['source'] = cities_found[1]  # Second city mentioned

        if 'DESTINATION' in template['placeholders'] and len(cities_found) >= 1:
            # Look for "to" keyword
            to_match = re.search(r'to\s+(\w+)', query_lower)
            if to_match and to_match.group(1).title() in cities_found:
                placeholders['destination'] = to_match.group(1).title()
            else:
                placeholders['destination'] = cities_found[0]  # First city mentioned

        # Extract date
        if 'DATE' in template['placeholders']:
            # Pattern: DD Month YYYY or DD/MM/YYYY
            date_pattern1 = r'(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+(\d{4})'
            date_pattern2 = r'(\d{1,2})/(\d{1,2})/(\d{4})'

            match = re.search(date_pattern1, query_lower)
            if match:
                day, month_str, year = match.groups()
                month_map = {'jan':1,'feb':2,'mar':3,'apr':4,'may':5,'jun':6,
                           'jul':7,'aug':8,'sep':9,'oct':10,'nov':11,'dec':12}
                month = month_map.get(month_str[:3], 12)
                placeholders['date'] = f"{year}-{month:02d}-{int(day):02d}"

        # Extract time
        if 'TIME' in template['placeholders']:
            time_pattern = r'(\d{1,2})\s*(am|pm)'
            match = re.search(time_pattern, query_lower)
            if match:
                hour, period = match.groups()
                hour = int(hour)
                if period == 'pm' and hour != 12:
                    hour += 12
                elif period == 'am' and hour == 12:
                    hour = 0
                placeholders['time'] = f"{hour:02d}"

        # Extract amount
        if 'AMOUNT' in template['placeholders']:
            amount_pattern = r'(\d+)\s*(?:rupees|rs|inr)?'
            match = re.search(amount_pattern, query_lower)
            if match:
                placeholders['amount'] = match.group(1)

        return placeholders

    def generate_sql(self, template, placeholders):
        """Generate SQL query from template and placeholders"""
        sql = template['sql_template']

        # Replace placeholders
        for key, value in placeholders.items():
            sql = sql.replace(f"{{{key}}}", str(value))

        return sql

    def execute_query(self, sql):
        """Execute SQL query and return results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute(sql)
            results = cursor.fetchall()

            # Get column names
            columns = [description[0] for description in cursor.description]

            conn.close()
            return results, columns
        except Exception as e:
            conn.close()
            return None, str(e)

    def process_query(self, user_query):
        """Main function to process user query"""
        print("\n" + "="*80)
        print("PROCESSING QUERY")
        print("="*80)
        print(f"User Query: {user_query}\n")

        # Step 1: Find best matching template
        print("Step 1: Finding best matching template...")
        best_template, score, all_scores = self.find_best_template(user_query)
        print(f"✅ Best Match: Template #{best_template['id']}")
        print(f"   Template: {best_template['template']}")
        print(f"   Similarity Score: {score:.4f} ({score*100:.2f}%)\n")

        # Show top 3 matches
        top_3_idx = all_scores.argsort()[-3:][::-1]
        print("   Top 3 Matches:")
        for idx in top_3_idx:
            print(f"   {idx+1}. {self.templates[idx]['description']}: {all_scores[idx]:.4f}")
        print()

        # Step 2: Extract placeholders
        print("Step 2: Extracting placeholder values...")
        placeholders = self.extract_placeholders(user_query, best_template)
        if placeholders:
            for key, value in placeholders.items():
                print(f"   [{key.upper()}] = {value}")
        else:
            print("   No placeholders extracted")
        print()

        # Step 3: Generate SQL
        print("Step 3: Generating SQL query...")
        sql = self.generate_sql(best_template, placeholders)
        print(f"   SQL: {sql}\n")

        # Step 4: Execute query
        print("Step 4: Executing query and fetching results...")
        results, columns = self.execute_query(sql)

        if results is None:
            print(f"   ❌ Error: {columns}")
            return

        if len(results) == 0:
            print("   ⚠️  No flights found matching your criteria")
            return

        print(f"   ✅ Found {len(results)} flight(s)\n")

        # Display results
        print("="*80)
        print("RESULTS")
        print("="*80)

        # Create DataFrame for better display
        df = pd.DataFrame(results, columns=columns)

        # Format for display
        display_columns = ['airline', 'flight_number', 'flight_date', 'departure_time', 
                          'source', 'destination', 'price', 'available_seats']
        df_display = df[display_columns]

        print(df_display.to_string(index=False))
        print("="*80)

        return df


# Main execution
if __name__ == "__main__":
    # Initialize demo
    demo = NLPtoSQLDemo()

    # Example queries to test
    test_queries = [
        "Get me Indigo flights to Delhi on 20 Dec 2025 at 7am from Mumbai",
        "Show flights from Mumbai to Delhi on 20 Dec 2025",
        "Show me cheapest flights to Delhi from Mumbai",
        "Show all Indigo flights from Mumbai",
        "Show flights under 5000 rupees to Delhi"
    ]

    print("\n" + "="*80)
    print("DEMO: TESTING WITH SAMPLE QUERIES")
    print("="*80)

    # Process first query as demo
    demo.process_query(test_queries[0])

    # Interactive mode
    print("\n\n" + "="*80)
    print("INTERACTIVE MODE")
    print("="*80)
    print("Enter your queries (or 'quit' to exit)\n")

    while True:
        user_input = input("Your query: ").strip()

        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Thank you for using NLP to SQL Demo!")
            break

        if not user_input:
            continue

        demo.process_query(user_input)

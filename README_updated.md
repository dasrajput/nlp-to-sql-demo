# NLP to SQL Demo - Travel Domain 🚀

A Natural Language Processing system that converts natural language queries into SQL queries using Sentence Transformers for semantic similarity matching.

## 📋 Project Overview

This project demonstrates an intelligent query system that:
- Accepts natural language queries from users (e.g., "Show me Indigo flights to Delhi on 20 Dec 2025")
- Uses semantic matching to find the best predefined template
- Extracts relevant placeholders (airline, date, time, cities, etc.)
- Generates and executes SQL queries automatically
- Returns flight results from a SQLite database

**Domain**: Travel/Flight Booking System

## 📸 Demo Screenshots

### System Initialization
![System Loading](screenshots/screenshot1.png)
*Model loading and template encoding process*

### Query Processing & Results
![Query Results](screenshots/screenshot2.png)
*Natural language query being processed and flight results displayed*

## 🎯 Key Features

- **Semantic Understanding**: Uses `sentence-transformers/all-mpnet-base-v2` model to understand query intent regardless of exact wording
- **Flexible Query Handling**: Understands different phrasings like "Get me flights", "Show flights", "Find flights"
- **Intelligent Placeholder Extraction**: Automatically identifies airlines, cities, dates, times, and prices
- **Domain-Specific Knowledge**: Includes airline names, city synonyms, and travel-specific vocabulary
- **Dynamic SQL Generation**: Converts matched templates into executable SQL queries
- **Real-time Results**: Queries actual database and displays flight information

## 🛠️ Technology Stack

- **Python 3.13+**
- **Sentence Transformers**: For semantic similarity matching (Hugging Face model)
- **PyTorch**: Deep learning framework powering the transformer model
- **SQLite**: Lightweight database for storing flight data
- **Pandas**: Data manipulation and display
- **Regular Expressions**: Pattern matching for placeholder extraction

## 📁 Project Structure

```
NLP2SQL/
├── travel_demo.db              # SQLite database with flight data
├── templates_config.json       # Predefined query templates and domain values
├── nlp_to_sql_demo.py         # Main application script
├── requirements.txt            # Python dependencies
├── .gitignore                 # Git ignore patterns
├── screenshots/               # Demo screenshots
│   ├── screenshot1.png
│   └── screenshot2.png
└── README.md                  # Project documentation
```

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd NLP2SQL
```

2. **Install required packages**
```bash
pip install -r requirements.txt
```

This will install:
- `sentence-transformers` (includes transformers, torch, and dependencies)
- `pandas` (for data display)

**Note**: First run will download the all-mpnet-base-v2 model (~438MB) from Hugging Face.

## 💻 Usage

### Running the Demo

```bash
python nlp_to_sql_demo.py
```

### Example Queries

Try these natural language queries:

1. **Full search with all parameters**:
   ```
   Get me Indigo flights to Delhi on 20 Dec 2025 at 7am from Mumbai
   ```

2. **Route and date search**:
   ```
   Show flights from Mumbai to Delhi on 20 Dec 2025
   ```

3. **Price-based search**:
   ```
   Show flights under 5000 rupees to Delhi
   ```

4. **Airline-specific search**:
   ```
   Show all Air India flights from Mumbai
   ```

5. **Cheapest flights**:
   ```
   Show me cheapest flights to Delhi from Mumbai
   ```

### Sample Output

```
================================================================================
PROCESSING QUERY
================================================================================
User Query: Get me Indigo flights to Delhi on 20 Dec 2025 at 7am from Mumbai

Step 1: Finding best matching template...
✅ Best Match: Template #1
   Similarity Score: 0.4603 (46.03%)

Step 2: Extracting placeholder values...
   [AIRLINE] = Indigo
   [DATE] = 2025-12-20
   [TIME] = 07
   [SOURCE] = Mumbai
   [DESTINATION] = Delhi

Step 3: Generating SQL query...
   SQL: SELECT * FROM flights WHERE airline='Indigo' AND flight_date='2025-12-20' 
        AND departure_time LIKE '07%' AND source='Mumbai' AND destination='Delhi'

Step 4: Executing query and fetching results...
   ✅ Found 1 flight(s)

================================================================================
RESULTS
================================================================================
airline flight_number flight_date departure_time source destination  price  available_seats
 Indigo        6E-123  2025-12-20       07:00:00 Mumbai       Delhi   4500               45
================================================================================
```

## 🗄️ Database Schema

### Flights Table

| Column | Type | Description |
|--------|------|-------------|
| flight_id | INTEGER | Primary key (auto-increment) |
| airline | VARCHAR(50) | Airline name (Indigo, Air India, SpiceJet, Vistara) |
| flight_number | VARCHAR(20) | Flight identifier (e.g., 6E-123) |
| flight_date | DATE | Date of flight |
| departure_time | TIME | Departure time |
| arrival_time | TIME | Arrival time |
| source | VARCHAR(50) | Departure city |
| destination | VARCHAR(50) | Arrival city |
| price | DECIMAL(10,2) | Ticket price in INR |
| available_seats | INTEGER | Number of seats available |
| duration_hours | DECIMAL(3,1) | Flight duration in hours |

**Database Stats**:
- 22 flights across 6 cities
- 4 airlines
- Routes: Mumbai-Delhi, Bangalore-Hyderabad, Chennai-Kolkata, and more
- Price range: ₹2,500 - ₹7,500

## 🎯 How It Works

### Architecture Flow

1. **User Input**: Natural language query entered
2. **Encoding**: Query converted to 768-dimensional vector using all-mpnet-base-v2
3. **Template Matching**: Cosine similarity calculated with predefined templates
4. **Best Match Selection**: Template with highest similarity score selected
5. **Placeholder Extraction**: Regular expressions and domain knowledge extract values
6. **SQL Generation**: Template's SQL pattern filled with extracted values
7. **Query Execution**: SQL executed on SQLite database
8. **Results Display**: Flight information formatted and displayed

### Predefined Templates

The system includes 5 query templates:

1. **Full Parameter Search**: `Show me [AIRLINE] flights on [DATE] at [TIME] to [DESTINATION] from [SOURCE]`
2. **Route + Date Search**: `Show flights from [SOURCE] to [DESTINATION] on [DATE]`
3. **Cheapest Flights**: `Show me cheapest flights to [DESTINATION] from [SOURCE]`
4. **Airline Search**: `Show all [AIRLINE] flights from [SOURCE]`
5. **Price Filter**: `Show flights under [AMOUNT] rupees to [DESTINATION]`

### Semantic Similarity

The system uses **sentence-transformers** with the `all-mpnet-base-v2` model:
- Pre-trained on 1+ billion sentence pairs
- Understands semantic meaning, not just keywords
- Handles synonyms and different phrasings
- Returns cosine similarity scores (0-1 range)

Example: "Get me flights", "Show flights", and "Find flights" all match the same template despite different wording.

## 🔧 Configuration

### Domain Values (`templates_config.json`)

**Supported Airlines**:
- Indigo (6E)
- Air India (AI)
- SpiceJet (SG)
- Vistara (UK)

**Supported Cities**:
- Mumbai (Bombay)
- Delhi (New Delhi)
- Bangalore (Bengaluru)
- Hyderabad
- Chennai (Madras)
- Kolkata (Calcutta)

**Synonyms**: The system handles alternate names in parentheses above.

## 📊 Model Information

**Model**: `sentence-transformers/all-mpnet-base-v2`

- **Architecture**: MPNet (Masked and Permuted Pre-training for Language Understanding)
- **Parameters**: ~110M
- **Embedding Dimension**: 768
- **Max Sequence Length**: 384 tokens
- **Training Data**: 1+ billion sentence pairs from multiple datasets
- **Performance**: State-of-the-art on semantic similarity tasks

**Source**: [Hugging Face Model Hub](https://huggingface.co/sentence-transformers/all-mpnet-base-v2)

## 🎓 Use Cases

This demo can be extended to other domains:

- **Banking**: "Transfer Rs 5000 to John", "Show last 3 months statements"
- **E-commerce**: "Show my orders in last 30 days", "Track my order"
- **Healthcare**: "Book appointment with cardiologist on Monday"
- **Customer Support**: Intent classification and ticket routing

## 🐛 Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'sentence_transformers'`
```bash
pip install sentence-transformers
```

**Issue**: `ModuleNotFoundError: No module named 'pandas'`
```bash
pip install pandas
```

**Issue**: Model download fails
- Check internet connection
- Model downloads from Hugging Face on first run (~438MB)
- Cached at `~/.cache/huggingface/`

**Issue**: No results found
- Verify database has data: Open `travel_demo.db` in DB Browser for SQLite
- Check date format in query (e.g., "20 Dec 2025")
- Ensure city/airline names match database values

## 📈 Future Enhancements

Potential improvements:
- [ ] Add more sophisticated NER for placeholder extraction
- [ ] Support for multi-leg flights and layovers
- [ ] Integrate with real flight APIs
- [ ] Add user feedback loop to improve template matching
- [ ] Voice input support
- [ ] Multi-language query support
- [ ] Add caching for frequent queries
- [ ] Web interface with Flask/FastAPI
- [ ] Support for more complex queries (e.g., "cheapest morning flights")

## 📝 Technical Details

### Placeholder Extraction Logic

- **Airlines**: Case-insensitive matching against predefined list
- **Cities**: Case-insensitive matching with synonym support
- **Dates**: Regex patterns for "DD Month YYYY" and "DD/MM/YYYY" formats
- **Time**: Regex for "H am/pm" format, converted to 24-hour
- **Amounts**: Numeric extraction with optional currency indicators

### SQL Query Construction

Templates use placeholders that are dynamically replaced:
```python
template: "SELECT * FROM flights WHERE airline='{airline}' AND source='{source}'"
placeholders: {'airline': 'Indigo', 'source': 'Mumbai'}
result: "SELECT * FROM flights WHERE airline='Indigo' AND source='Mumbai'"
```

## 👥 Contributing

Contributions are welcome! Areas for improvement:
- Enhanced placeholder extraction algorithms
- Additional query templates
- Support for more airlines and routes
- Better error handling
- Unit tests

## 📄 License

This project is created for educational and demonstration purposes.

## 🙏 Acknowledgments

- **Hugging Face** for the sentence-transformers library and pre-trained models
- **UKPLab** for developing and maintaining sentence-transformers
- **Microsoft** for the MPNet architecture

## 📞 Contact

For questions or feedback about this demo, please reach out to your project supervisor.

---

**Built with ❤️ using Sentence Transformers and Python**

*Demo created for AI/ML internship project - NLP to SQL conversion system*

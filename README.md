

\# Healthcare AI Chatbot



An interactive healthcare claims analytics assistant built

using Python, DuckDB, SQL, Streamlit, and Plotly.



\## Project Overview



This project enables healthcare analysts to explore claims,

provider performance, financial reconciliation, and monthly

trends through a conversational interface.



The application uses synthetic healthcare data from Synthea.



\## Key Features



\- Conversational healthcare analytics interface

\- Real-time SQL query execution

\- Healthcare claims overview

\- Top 10 provider analysis

\- Monthly claims trends

\- Claim status distribution

\- Payment reconciliation

\- Interactive charts and tables

\- CSV export

\- Conversation history

\- Read-only database connection

\- SQL security validation



\## Technology Stack



\- Python 3.13

\- DuckDB

\- SQL

\- Pandas

\- Streamlit

\- Plotly

\- Pytest

\- Git and GitHub



\## Architecture



User Question

&#x20;   |

Streamlit Chat Interface

&#x20;   |

Question Intent Detection

&#x20;   |

Healthcare Analytics Engine

&#x20;   |

SQL Validation and Security

&#x20;   |

DuckDB Database

&#x20;   |

Analytics Response and Visualization



\## Dataset Metrics



| Metric | Value |

|---|---:|

| Total Claims | 9,421 |

| Claim Transactions | 85,047 |

| Total Patients | 108 |

| Total Providers | 278 |

| Total Charges | $15,795,506.28 |

| Total Payments | $15,795,506.28 |

| Reconciliation Difference | $0.00 |



\## Project Structure



&#x20;   healthcare-ai-chatbot/

&#x20;   ├── database/

&#x20;   │   ├── connection.py

&#x20;   │   ├── query\_engine.py

&#x20;   │   └── analytics.py

&#x20;   ├── tests/

&#x20;   ├── screenshots/

&#x20;   ├── app.py

&#x20;   ├── config.py

&#x20;   ├── requirements.txt

&#x20;   ├── .gitignore

&#x20;   └── README.md



\## Installation



&#x20;   git clone https://github.com/SridharReddy7777/healthcare-ai-chatbot.git

&#x20;   cd healthcare-ai-chatbot

&#x20;   python -m venv .venv



Activate the virtual environment and install dependencies:



&#x20;   python -m pip install -r requirements.txt



Place the synthetic healthcare database at:



&#x20;   data/healthcare.duckdb



The database is excluded from version control.



\## Run the Application



&#x20;   python -m streamlit run app.py



Open the local URL displayed in the terminal.



\## Testing



&#x20;   python -m pytest tests -v



Current test results: 12 out of 12 tests passed.



\## Security



\- Read-only database access

\- External database access disabled

\- SQL modification statements blocked

\- Multiple SQL statements blocked

\- Query result limits

\- Environment variables excluded from Git



\## Development Roadmap



\- \[x] Project setup

\- \[x] Database integration

\- \[x] SQL query engine

\- \[x] Healthcare analytics functions

\- \[x] Streamlit chatbot interface

\- \[x] Interactive visualization implementation

\- \[ ] Complete browser integration testing

\- \[ ] LLM integration

\- \[ ] Natural language to SQL

\- \[ ] Retrieval-Augmented Generation (RAG)

\- \[ ] Agentic AI workflows

\- \[ ] Cloud deployment



\## Related Project



Healthcare Claims Analytics Platform:



https://github.com/SridharReddy7777/healthcare-claims-analytics



\## Author



Sridhar Reddy Shivam



Data Engineer | Analytics Engineer | AI Enthusiast



Portfolio:

https://musical-liger-bd910c.netlify.app/



\## Disclaimer



This project uses synthetic healthcare data for educational

and portfolio purposes. No real patient information is used.




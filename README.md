# California License Plate Checker  

![CI](https://github.com/brivera2524/california-plate-checker/actions/workflows/ci.yml/badge.svg)  

A Python application demonstrating **asynchronous programming, parallel task execution, testing, and CLI design**.  
It validates batches of license plates via the California DMV site and saves results to CSV.  
The project emphasizes scalable, maintainable code practices with automated tests and CI.  

---

## Features  
- **Asynchronous Workers**: Uses `asyncio` + `aiohttp` for efficient, non-blocking requests  
- **Concurrent Execution**: Multi-worker setup to process large input sets quickly  
- **Input Validation**: Filters and normalizes plate numbers before processing  
- **Command Line Interface (CLI)**: Flexible options for input, output, and concurrency  
- **CSV Export**: Structured results for analysis or record-keeping  
- **Automated Testing & CI**: Pytest suite with async tests and GitHub Actions workflow  

---

## Requirements  
- Python 3.9+  
- Dependencies in `requirements.txt`  

For development & testing:  
```bash
pip install -r requirements-dev.txt
```  

---

## Usage  
Clone the repository and install dependencies:  
```bash
pip install -r requirements.txt
```  

Run with a text file of plate numbers:  
```bash
python run.py -i plates.txt -o results.csv -w 5
```  

Or run as a module:  
```bash
python -m plate_checker -i plates.txt -o results.csv -w 5
```  

### Arguments  
| Argument | Short | Long       | Description                        | Default |
|----------|-------|------------|------------------------------------|---------|
| `-i`     |       | `--input`  | Input file with plate numbers      | Required if not using `-t` |
| `-t`     |       | `--topic`  | (Optional) Generate plate ideas with OpenAI | Requires `-n` |
| `-n`     |       | `--num-plates` | Number of plates to generate (with `-t`) | Required with `-t` |
| `-o`     |       | `--output` | Output CSV file                    | Required |
| `-w`     |       | `--workers`| Number of concurrent workers       | `10` |  

---

## Testing  
Run the test suite:  
```bash
pytest
```  

The CI pipeline runs automatically on every push and pull request.  
It checks multiple Python versions and ensures all tests pass before merging.  

---

## Project Structure  
```
.
├── README.md
├── run.py
├── plate_checker/
│   ├── __init__.py
│   ├── __main__.py
│   ├── config.py
│   ├── utils.py
│   ├── worker.py
│   └── plate_generator.py
├── tests/
│   ├── test_utils.py
│   ├── test_worker.py
│   └── test_main.py
├── requirements.txt
├── requirements-dev.txt
└── test_plates.txt
```  

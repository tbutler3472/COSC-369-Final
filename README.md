# Software Engineering Final Project

## Project Overview

For our final project, we used Prolog, Datalog, Neo4j, and Popper to classify integers based on their prime factorization. We also revisited our midterm project and expanded its functionality by creating an AI-based question-answering system that allows users to ask questions about professors, class schedules, office hours, and syllabus information.

The purpose of this project was to demonstrate the different ways information can be represented, processed, and used to derive new information.

## Project Structure

- Midterm_Project - Original midterm project
- Final Project
  - Question1_Prolog
  - Question2_Datalog
  - Question3_Neo4j
  - Question4_Popper
  - Question5_QuestionAnswering
- Enrollment info.xlsx
- README.md

## Integer Classification

We used the same 15 integers across our first four implementations so that we could compare the results between the different systems.

Integers used:

7, 12, 15, 16, 27, 30, 36, 42, 49, 60, 66, 70, 77, 105, 121

The five classifications used in this project were:

- Prime
- Prime Power
- Semiprime
- Sphenic
- Square-Free

For our implementations, prime numbers are also considered prime powers since their exponent is one.

## Question 1 - Prolog

For the first question, we used Prolog to create facts representing the prime factors of each integer and their corresponding exponents. From there, we created rules to determine which classifications each integer belongs to.

### Requirements

- SWI-Prolog

### How to Run

From the main project folder:

```powershell
cd "Final Project/Question1_Prolog"
swipl integer_classification.pl
```

Run the following queries:

```prolog
run_tests.
category_results.
overlapping_classes.
classify(49, Classes).
classify(30, Classes).
```

To exit:

```prolog
halt.
```

### Results

All 15 integers were classified correctly, with 10 of them belonging to multiple categories.

## Question 2 - Datalog

For the second question, we used pyDatalog to classify the same 15 integers. Unlike our Prolog implementation, we used relations to represent the integers, prime factors, and their corresponding exponents.

### Requirements

- Python
- pyDatalog

### Installation

```powershell
python -m pip install pyDatalog
```

### How to Run

From the main project folder:

```powershell
cd "Final Project/Question2_Datalog"
python integer_classification.py
```

### Results

All 15 integers were classified correctly, and we received the same results as our Prolog implementation.

## Question 3 - Neo4j

For the third question, we used Neo4j to represent integers, prime factors, and classification categories through nodes and relationships.

We stored the exponent of each prime factor as a property of its relationship with the corresponding integer. From there, we used Cypher queries to determine which classifications each integer belongs to.

### Requirements

- Neo4j Desktop
- Local Neo4j database

### How to Run

1. Open Neo4j Desktop.
2. Create and start a local database.
3. Open the query interface.
4. Open the integer_classification.cypher file located in the Question3_Neo4j folder.
5. Run each section of the file in order.

The file contains queries for creating nodes and relationships, determining classifications, identifying overlapping classifications, and displaying a graph visualization.

### Results

- All 15 integers were classified correctly.
- 10 integers belonged to multiple categories.
- 31 prime factor relationships were created.
- 23 classification relationships were created.

We also created a graph visualization using the integers 7, 15, 30, 49, and 60.

## Question 4 - Popper

For the fourth question, we used Popper to discover classification rules through inductive logic programming.

Instead of directly providing the classification rules, we provided background knowledge, positive and negative examples, and a learning bias that determines which predicates Popper can use.

We used Popper to discover rules for three classifications:

- Prime Power
- Semiprime
- Sphenic

### Requirements

- Ubuntu or Windows Subsystem for Linux (WSL)
- SWI-Prolog
- Python
- Git
- uv
- Popper

### Installation

If WSL is not installed, run the following command in PowerShell:

```powershell
wsl --install
```

Run the following commands inside Ubuntu:

```bash
sudo apt update
sudo apt install -y swi-prolog git curl coreutils build-essential python3-dev
```

Install uv:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
```

Clone and install Popper:

```bash
git clone https://github.com/logic-and-learning-lab/Popper.git ~/Popper
cd ~/Popper
CFLAGS="-std=gnu17" uv sync --python 3.14
```

Verify the installation:

```bash
uv run popper.py --help
```

### Generating the Training and Testing Data

Navigate to the Question4_Popper folder inside Ubuntu. The path will depend on where the project is stored.

```bash
PROJECT_DIR="$PWD"
python3 generate_data.py
```

### Running Popper

```bash
cd ~/Popper
uv run popper.py "$PROJECT_DIR/prime_power"
uv run popper.py "$PROJECT_DIR/semiprime"
uv run popper.py "$PROJECT_DIR/sphenic"
```

### Discovered Rules

```prolog
prime_power(V0):- one_distinct_factor(V0).

semiprime(V0):- two_total_factors(V0).

sphenic(V0):- three_distinct_factors(V0),all_exponents_one(V0).
```

### Testing the Rules

```bash
cd "$PROJECT_DIR"
swipl -q -s test_learned_rules.pl -g main -t halt
```

### Results

Popper successfully discovered rules for all three classifications with 100% precision and recall on our training data.

From there, we tested the discovered rules using 15 additional integers that were not included in the training data. All 15 integers were classified correctly across the three learned categories, resulting in a testing accuracy of 100% on our selected dataset.

## Question 5 - AI-Based Question Answering System

For the fifth question, we revisited our midterm project and expanded its functionality by creating an AI-based question-answering system.

Instead of requiring users to select from predefined options, our system allows users to ask questions naturally and receive responses based on information extracted from our two input files.

### Input Files

- Enrollment info.xlsx
- Midterm_Project/Syllabus.docx

### Technologies Used

- Python
- Pandas
- OpenPyXL
- python-docx
- Scikit-learn
- Joblib
- TF-IDF
- Logistic Regression
- RAG
- Ollama
- Llama 3.2
- Tkinter

### How the System Works

We first extract information from our two input files to create a knowledge base containing facts about professors, class schedules, office hours, grading, and syllabus policies.

From there, we use TF-IDF and logistic regression to train a model to recognize the intent of each question. We also use RAG to retrieve relevant information from our knowledge base and provide it to a locally running Llama 3.2 model to generate responses.

We implemented logical reasoning to determine professor availability and conversational memory to allow users to ask follow-up questions without having to repeat information.

### Installation

Install the required Python packages:

```powershell
python -m pip install pandas openpyxl python-docx scikit-learn joblib
```

Tkinter is included with most standard Python installations.

Install Ollama:

https://ollama.com/download

Download the language model:

```powershell
ollama pull llama3.2:3b
```

Verify that the model is installed:

```powershell
ollama list
```

Make sure Ollama is running before starting the application.

### Generating the Knowledge Base

From the main project folder:

```powershell
cd "Final Project/Question5_QuestionAnswering"
python knowledge_base.py
```

This generates the following files:

- knowledge_base.json
- learned_facts.json
- learned_rules.json

### Training the System

```powershell
python train.py
```

This generates the following files:

- intent_model.joblib
- retrieval_model.joblib

We trained the intent classification model using 70 questions across 13 categories. Llama 3.2 is a pretrained model that we use to generate responses rather than a model we trained ourselves.

### Running the Terminal Application

```powershell
python agent.py
```

Users can enter questions directly into the terminal. To exit the application, type exit.

### Running the Graphical User Interface

```powershell
python gui.py
```

Users can enter questions into the input box and press Enter or click Send to receive a response.

The Clear Chat button allows users to start a new conversation.

### Example Questions

- Can you give me a breakdown of how my final grade is calculated?
- Where and when does CTEC 435 meet?
- Who teaches CTEC 350?
- Can I meet Agboli at noon on Thursday?
- What about at 4:00 PM?
- Where is his office?
- What happens if I submit an assignment late?
- What topics are covered during week 2?

### Testing the System

To evaluate the trained intent classification model:

```powershell
python evaluate.py
```

To save the testing results:

```powershell
python evaluate.py | Tee-Object -FilePath test_results.txt
```

### Results

| Description | Result |
|---|---:|
| Knowledge base records | 207 |
| Course records | 57 |
| Faculty records | 20 |
| Training questions | 70 |
| Question categories | 13 |
| Testing questions | 30 |
| Correct predictions | 21 |
| Incorrect predictions | 9 |
| Intent classification accuracy | 70% |

After evaluating the trained model using our separate testing dataset, the model correctly classified 21 out of 30 questions, resulting in an intent classification accuracy of 70%.

We also tested the application through our graphical user interface. The system successfully retrieved grading percentages, class schedules, professor office hours, and answered follow-up questions.

The 70% accuracy represents the performance of our intent classification model rather than the overall accuracy of the generated responses.

### Why We Used a Local AI Model

We decided to use Ollama and Llama 3.2 so that the application could generate responses locally without requiring a paid external AI API.

An internet connection is initially needed to install the dependencies and download the model. After that, the application can generate responses locally.

### Limitations and Future Improvements

Some limitations we identified were that the accuracy of the retrieved information could depend on how the question was phrased and that response generation could take some time.

Some improvements we could make in the future include:

- Expanding the training dataset.
- Improving retrieval accuracy.
- Improving the handling of misspelled professor names.
- Reducing response generation time.
- Improving the accuracy of generated responses.

The sample faculty office hours and contact information are for demonstration purposes and have not been verified.

## Original Midterm Project

The Midterm_Project folder contains our original midterm implementation, which used Python, C, Prolog, a static library, and a Makefile to extract and format information about class schedules and professor office hours.

The static library contains the formatting functionality used by our C program. The Makefile was used to compile the source files, create the static library, and link it to the main program.

For our final project, we created a separate Python implementation that uses the original input files and expands the functionality of our midterm project.

The original midterm files were moved into a separate folder to better organize the repository. Some file paths may need to be adjusted when rebuilding the original midterm project.

## Overall Results

| Implementation | Results |
|---|---|
| Prolog | 15/15 integers correctly classified |
| Datalog | 15/15 integers correctly classified |
| Neo4j | 15/15 integers correctly classified |
| Popper | 15/15 unseen integers correctly classified across three learned categories |
| AI Question Answering | 21/30 question intents correctly classified |

## Conclusion

Throughout this project, we were able to demonstrate the differences between deductive and inductive reasoning.

Our Prolog, Datalog, and Neo4j implementations used existing facts and predefined rules to derive classifications, while our Popper implementation discovered rules using background knowledge and training examples.

Our final implementation demonstrated how machine learning, logical reasoning, information retrieval, and generative AI can work together to answer questions using information extracted from existing documents.

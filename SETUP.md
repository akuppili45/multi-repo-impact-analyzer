# Setup Instructions

## Step 1: Create Virtual Environment

```bash
cd /home/messx/Projects/multi-repo-impact-analyzer

# Create virtual environment
python3 -m venv venv

# If the above fails, try:
virtualenv venv
# or
python3 -m virtualenv venv
```

## Step 2: Activate Virtual Environment

```bash
source venv/bin/activate
```

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 4: Configure Environment

```bash
cp .env.example .env
# Edit .env and add your API keys
```

## Step 5: Verify Setup

```bash
python3 -m pytest --version
python3 -c "import langgraph; print('LangGraph installed successfully')"
```

---

**Note**: If you encounter issues creating the venv, you can also use conda:

```bash
conda create -n impact-analyzer python=3.11
conda activate impact-analyzer
pip install -r requirements.txt
```




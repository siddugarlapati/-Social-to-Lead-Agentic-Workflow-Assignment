# Setup Instructions (Step by Step)

This guide will walk you through everything you need to run the AutoStream AI Agent on your computer. Even if you have never done anything like this before, just follow each step carefully and you will be fine.

## Table of Contents

1. [Installing Python](#1-installing-python)
2. [Installing VS Code](#2-installing-vs-code)
3. [Getting the Project Code](#3-getting-the-project-code)
4. [Setting Up the Project](#4-setting-up-the-project)
5. [Choosing Your AI Model](#5-choosing-your-ai-model)
6. [Creating the .env File](#6-creating-the-env-file)
7. [Running the App](#7-running-the-app)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Installing Python

You need Python 3.9 or newer. Here is how to check if you already have it.

**Step 1:** Open your Terminal (Mac) or Command Prompt (Windows).

On Mac: Press `Cmd + Space`, type `Terminal`, and press Enter.
On Windows: Press `Windows key`, type `cmd`, and press Enter.

**Step 2:** Type this and press Enter:

```
python3 --version
```

If you see something like `Python 3.11.5` or any number 3.9 or higher, you are good. Skip to the next section.

If you get an error or the version is too old, go to https://www.python.org/downloads/ and download the latest version. Run the installer, and make sure to check the box that says **"Add Python to PATH"** during installation.

---

## 2. Installing VS Code

If you don't have VS Code installed:

**Step 1:** Go to https://code.visualstudio.com/

**Step 2:** Click the big blue Download button. It will auto detect your operating system.

**Step 3:** Run the downloaded file and follow the installation steps. Just click Next/Continue through everything.

**Step 4:** Open VS Code after installation.

---

## 3. Getting the Project Code

**Step 1:** Open VS Code.

**Step 2:** Click on `Terminal` in the top menu bar, then click `New Terminal`. A terminal panel will open at the bottom of VS Code.

**Step 3:** Type this command and press Enter (this downloads the project):

```
git clone https://github.com/siddugarlapati/-Social-to-Lead-Agentic-Workflow-Assignment.git
```

If you get an error saying git is not found:
Go to https://git-scm.com/downloads and install Git first. Then try the command again.

**Step 4:** Open the project folder in VS Code:

Click `File` > `Open Folder` and navigate to the folder called `-Social-to-Lead-Agentic-Workflow-Assignment` that was just created. Select it and click Open.

---

## 4. Setting Up the Project

**Step 1:** Open the Terminal inside VS Code (click `Terminal` > `New Terminal` from the top menu).

**Step 2:** Create a virtual environment. Type this and press Enter:

```
python3 -m venv venv
```

**Step 3:** Activate the virtual environment:

On Mac/Linux:
```
source venv/bin/activate
```

On Windows:
```
venv\Scripts\activate
```

You should see `(venv)` appear at the beginning of your terminal line. This means it worked.

**Step 4:** Install all the required packages:

```
pip install -r requirements.txt
```

This will download and install everything the project needs. It might take a minute or two. Wait until it finishes.

---

## 5. Choosing Your AI Model

The agent needs an AI model (LLM) to work. You have three options. Pick whichever one is easiest for you.

### Option A: OpenAI (GPT-4o-mini) — Recommended for beginners

This is the easiest option. You just need an API key from OpenAI. It costs a tiny amount per message (usually a few cents for testing).

**How to get your OpenAI API Key:**

**Step 1:** Go to https://platform.openai.com/signup

**Step 2:** Create an account. You can sign up with your Google account or email.

**Step 3:** After signing in, you might need to add a payment method. Go to https://platform.openai.com/account/billing and add a credit or debit card. You can set a spending limit (like $5) so you don't accidentally spend too much. For testing this project, you will spend less than $1.

**Step 4:** Now go to https://platform.openai.com/api-keys

**Step 5:** Click the green button that says **"+ Create new secret key"**.

**Step 6:** Give it any name (like "autostream test") and click **Create secret key**.

**Step 7:** You will see a long key that starts with `sk-`. **Copy this key immediately and save it somewhere.** You will not be able to see it again after you close the popup.

The key looks something like this (yours will be different):
```
sk-proj-abc123def456ghi789jkl012mno345pqr678stu901vwx234
```

**Keep this key safe. Do not share it publicly or commit it to GitHub.**

---

### Option B: Google Gemini (Gemini 1.5 Flash) — Free tier available

Google offers free API access with generous limits, which makes this a great option if you don't want to spend any money.

**How to get your Gemini API Key:**

**Step 1:** Go to https://aistudio.google.com/apikey

**Step 2:** Sign in with your Google account.

**Step 3:** Click **"Create API Key"**.

**Step 4:** If it asks you to select a Google Cloud project, just click **"Create API key in new project"**. It will create one for you automatically.

**Step 5:** You will see your API key on screen. It looks something like this:
```
AIzaSyC1a2B3c4D5e6F7g8H9i0JkLmNoPqRsTuV
```

**Step 6:** Copy this key and save it somewhere safe.

**Note:** The free tier gives you 15 requests per minute, which is more than enough for testing.

---

### Option C: Ollama (Local, completely free, no internet needed)

This option runs the AI model entirely on your own computer. No API keys needed, no costs, and it works offline. However, it requires downloading a large model file (about 2 GB) and your computer needs decent specs.

**How to set up Ollama:**

**Step 1:** Go to https://ollama.ai/ and click **Download**.

**Step 2:** Install it like any other app. On Mac, drag it to Applications. On Windows, run the installer.

**Step 3:** Open your Terminal (not inside VS Code, a regular Terminal window).

**Step 4:** Type this to start the Ollama server:
```
ollama serve
```

**Step 5:** Open a **second** Terminal window (keep the first one running) and type:
```
ollama pull llama3.2:3b
```

This downloads the AI model. It is about 2 GB so it might take a few minutes depending on your internet speed. Wait for it to finish.

**Step 6:** That is it. Leave the `ollama serve` terminal running whenever you want to use the app.

---

## 6. Creating the .env File

The `.env` file is where you put your API key so the app knows which AI model to use. Here is how to create it in VS Code.

### What is a .env file?

A `.env` file is just a simple text file that stores settings (like API keys) for your project. The dot at the beginning of the name makes it a hidden file on Mac/Linux. The app reads this file when it starts up.

### Creating the .env file in VS Code

**Step 1:** Make sure you have the project folder open in VS Code (you should see all the project files in the left sidebar like `app.py`, `README.md`, etc.)

**Step 2:** In the left sidebar (the file explorer), right click on an empty area and select **"New File"**.

**Step 3:** Type the name exactly as `.env` (including the dot at the start) and press Enter.

**Step 4:** The file will open in the editor. Now type the content based on which option you chose:

**If you chose Option A (OpenAI):**

Type this in the `.env` file, replacing the placeholder with your actual key:

```
OPENAI_API_KEY=sk-your-actual-key-here
```

For example, if your key is `sk-proj-abc123`, the file should contain:
```
OPENAI_API_KEY=sk-proj-abc123
```

**If you chose Option B (Gemini):**

Type this in the `.env` file, replacing the placeholder with your actual key:

```
GEMINI_API_KEY=your-actual-key-here
```

For example, if your key is `AIzaSyC1a2B3c4D5`, the file should contain:
```
GEMINI_API_KEY=AIzaSyC1a2B3c4D5
```

**If you chose Option C (Ollama):**

You do NOT need to create a `.env` file at all. The app defaults to Ollama automatically. Just make sure `ollama serve` is running in a separate terminal.

### Important things about the .env file

1. There should be **no spaces** around the `=` sign. Write `OPENAI_API_KEY=sk-abc` not `OPENAI_API_KEY = sk-abc`.

2. Do **not** put quotes around the key. Write `OPENAI_API_KEY=sk-abc` not `OPENAI_API_KEY="sk-abc"`.

3. The `.env` file should be in the **root folder** of the project (same level as `app.py` and `README.md`), not inside any subfolder.

4. Only set **one** API key. If you set both OpenAI and Gemini keys, the app will use OpenAI.

5. **Never upload this file to GitHub.** The `.gitignore` file already prevents this, so you don't need to worry about it.

**Step 5:** Save the file by pressing `Ctrl + S` (Windows) or `Cmd + S` (Mac).

---

## 7. Running the App

Now you can run the app. Make sure your terminal in VS Code shows `(venv)` at the start (meaning the virtual environment is active). If it does not, run `source venv/bin/activate` (Mac) or `venv\Scripts\activate` (Windows) again.

**Step 1:** In the VS Code terminal, type:

```
python3 app.py
```

**Step 2:** You should see output like this:

```
[Config] Using OpenAI GPT-4o-mini
[RAG] Building FAISS index from 13 chunks...
 * Running on http://127.0.0.1:5001
```

(The first line will say whichever model you configured.)

**Step 3:** Open your web browser (Chrome, Safari, Firefox, whatever you use).

**Step 4:** In the address bar, type `http://localhost:5001` and press Enter.

**Step 5:** You should see the AutoStream chat interface. Start chatting!

Try these messages in order to see the full flow:
1. "Hi, tell me about your pricing"
2. "I want to try the Pro plan for my YouTube channel"
3. Type your name when asked
4. Type your email when asked
5. Type "YouTube" when asked for your platform

**Step 6:** To stop the app, go back to the VS Code terminal and press `Ctrl + C`.

---

## 8. Troubleshooting

### "No module named ..." error when running

This means the packages are not installed. Make sure:
1. Your virtual environment is active (you see `(venv)` in terminal)
2. Run `pip install -r requirements.txt` again

### "Connection refused" or "Cannot connect to Ollama"

If you are using Ollama (Option C):
1. Make sure `ollama serve` is running in a separate terminal
2. Make sure you pulled the model with `ollama pull llama3.2:3b`

### "Invalid API key" or "Authentication error"

If using OpenAI or Gemini:
1. Double check your API key in the `.env` file
2. Make sure there are no extra spaces or quotes
3. Make sure the key has not expired or been revoked

### "Rate limit exceeded"

If using Gemini free tier:
Wait a minute and try again. The free tier has a limit of 15 requests per minute.

### The page is blank or shows an error

1. Check the terminal for error messages
2. Make sure the app is still running (you should see the Flask server output)
3. Try refreshing the page with `Ctrl + R` or `Cmd + R`

### "python3 not found"

Try using `python` instead of `python3`. On some systems the command is different.

### VS Code does not show the .env file in the sidebar

Hidden files (starting with a dot) might be hidden by default. The file is still there. You can verify by typing `cat .env` in the terminal. If you need to edit it, type `code .env` in the terminal to open it.

---

## Quick Summary

| Step | What to do |
|------|-----------|
| 1 | Install Python 3.9+ |
| 2 | Install VS Code |
| 3 | Clone the repo |
| 4 | Create venv and install packages |
| 5 | Get an API key (OpenAI, Gemini, or set up Ollama) |
| 6 | Create `.env` file with your key |
| 7 | Run `python3 app.py` and open `localhost:5001` |

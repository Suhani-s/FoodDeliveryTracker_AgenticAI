# 🍕 Food Delivery Tracking System — Agentic AI
**DTI Apprenticeship | Agentic AI Track | Capstone Project**

---

## 📌 Project Overview
An AI-powered food delivery tracking system where an Agentic AI assistant handles restaurant browsing, order placement, real-time tracking, complaint management, and order cancellation — all through a natural conversational interface.

## 🧠 Agentic AI Architecture
```
User Message → Intent Detection → Tool Selection → Tool Execution → Natural Language Response
```
The agent uses 7 independent tools, selected dynamically based on user intent.

## 🚀 How to Run

### Prerequisites
```bash
pip install flask
```

### Start the Server
```bash
python app.py
```

### Open in Browser
```
http://127.0.0.1:5000
```

## 💬 Sample Commands to Try
| Command | What it does |
|---------|-------------|
| `Show me restaurants` | Lists all restaurants |
| `Menu for R001` | Shows Spice Garden's menu |
| `Place order from R001 items M001,M004 to 45 MG Road` | Places an order |
| `Track ORD12345` | Tracks order status |
| `Advance ORD12345` | Simulates next delivery stage |
| `Cancel ORD12345` | Cancels the order |
| `Complaint about ORD12345 food was cold` | Raises a complaint ticket |

## 🗂️ Project Structure
```
food_delivery_tracker/
├── app.py              ← Main Flask backend + Agentic AI engine
├── templates/
│   └── index.html      ← Chat UI frontend
├── generate_docs.py    ← PDF documentation generator
└── README.md           ← This file
```

## 🍴 Restaurants Available
| ID | Name | Cuisine |
|----|------|---------|
| R001 | Spice Garden | Indian |
| R002 | Tokyo Bites | Japanese |
| R003 | Pizza Palace | Italian |
| R004 | Burger Barn | American |
| R005 | Green Bowl | Vegan |

## 📋 Tech Stack
- **Backend**: Python 3 + Flask
- **AI Agent**: Custom intent-detection engine with 7 tools
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript
- **Docs**: ReportLab PDF generation

---
*Individual project. No plagiarism.*

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak
)
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate
import io

# ── COLORS ──
ORANGE   = colors.HexColor("#FF6B35")
DARK     = colors.HexColor("#0d0d0f")
GRAY     = colors.HexColor("#444450")
LGRAY    = colors.HexColor("#f5f5f7")
WHITE    = colors.white
GREEN    = colors.HexColor("#06D6A0")
ACCENT2  = colors.HexColor("#FFD166")

PAGE_W, PAGE_H = A4
MARGIN = 2.2 * cm


# ── PAGE NUMBERING ──
def add_page_number(canvas_obj, doc):
    canvas_obj.saveState()
    canvas_obj.setFont("Helvetica", 9)
    canvas_obj.setFillColor(GRAY)
    page_num = canvas_obj.getPageNumber()
    canvas_obj.drawRightString(PAGE_W - MARGIN, MARGIN * 0.6, f"{page_num}")
    # Footer line
    canvas_obj.setStrokeColor(colors.HexColor("#e0e0e8"))
    canvas_obj.setLineWidth(0.5)
    canvas_obj.line(MARGIN, MARGIN * 0.85, PAGE_W - MARGIN, MARGIN * 0.85)
    canvas_obj.restoreState()


def build_pdf(output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=MARGIN,
        leftMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN + 0.5 * cm,
    )

    styles = getSampleStyleSheet()

    # Custom styles — Arial equivalent (Helvetica in reportlab)
    H1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=15,
                         textColor=DARK, spaceAfter=6, spaceBefore=10,
                         alignment=TA_LEFT)

    H2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=14,
                         textColor=ORANGE, spaceAfter=4, spaceBefore=14,
                         alignment=TA_LEFT)

    H3 = ParagraphStyle("H3", fontName="Helvetica-Bold", fontSize=12,
                         textColor=DARK, spaceAfter=3, spaceBefore=8,
                         alignment=TA_LEFT)

    BODY = ParagraphStyle("BODY", fontName="Helvetica", fontSize=12,
                           leading=18, alignment=TA_JUSTIFY,
                           textColor=colors.HexColor("#1a1a2e"))

    SMALL = ParagraphStyle("SMALL", fontName="Helvetica", fontSize=10,
                            leading=14, alignment=TA_JUSTIFY,
                            textColor=GRAY)

    CENTER = ParagraphStyle("CENTER", fontName="Helvetica", fontSize=12,
                             alignment=TA_CENTER, textColor=DARK)

    COVER_TITLE = ParagraphStyle("CT", fontName="Helvetica-Bold", fontSize=22,
                                  textColor=WHITE, alignment=TA_CENTER, leading=28)

    COVER_SUB = ParagraphStyle("CS", fontName="Helvetica", fontSize=13,
                                textColor=colors.HexColor("#ffd166"),
                                alignment=TA_CENTER, leading=20)

    COVER_META = ParagraphStyle("CM", fontName="Helvetica", fontSize=12,
                                 textColor=colors.HexColor("#ccccdd"),
                                 alignment=TA_CENTER, leading=18)

    story = []


    # ══════════════════════════════════════════════
    # PAGE 1 — COVER
    # ══════════════════════════════════════════════

    # Cover background via table
    cover_data = [[Paragraph(
        "<br/><br/><br/>🍕<br/><br/>"
        "<b>Food Delivery Tracking System</b><br/>"
        "with Agentic AI",
        COVER_TITLE
    )]]

    cover_table = Table(cover_data, colWidths=[PAGE_W - 2 * MARGIN])
    cover_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DARK),
        ("ALIGN",      (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 60),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 40),
        ("ROUNDEDCORNERS", [12]),
    ]))
    story.append(cover_table)
    story.append(Spacer(1, 18))

    meta_data = [[
        Paragraph("Student Name", H3),
        Paragraph("[Your Full Name]", BODY),
    ], [
        Paragraph("Roll Number", H3),
        Paragraph("[Your Roll Number]", BODY),
    ], [
        Paragraph("Batch / Program", H3),
        Paragraph("DTI Apprenticeship — Agentic AI", BODY),
    ], [
        Paragraph("Submission Date", H3),
        Paragraph("April 21, 2026", BODY),
    ]]

    meta_table = Table(meta_data, colWidths=[5 * cm, 11 * cm])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LGRAY),
        ("FONTNAME",   (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE",   (0, 0), (-1, -1), 12),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [LGRAY, WHITE]),
        ("GRID",       (0, 0), (-1, -1), 0.5, colors.HexColor("#ddddee")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING",   (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 8),
    ]))
    story.append(meta_table)
    story.append(PageBreak())


    # ══════════════════════════════════════════════
    # PAGE 2 — PROBLEM STATEMENT & SOLUTION
    # ══════════════════════════════════════════════

    story.append(Paragraph("1. Problem Statement", H2))
    story.append(HRFlowable(width="100%", thickness=1, color=ORANGE, spaceAfter=8))

    story.append(Paragraph(
        "The food delivery industry has grown exponentially in recent years, yet customer experience "
        "remains a persistent pain point. Customers frequently face challenges such as lack of real-time "
        "order visibility, difficulty reaching support for complaints, absence of intelligent delivery "
        "time estimates, and fragmented communication between the restaurant, the delivery agent, and "
        "the end customer. Traditional systems rely on rigid interfaces and manual support, leading "
        "to frustration and customer churn.",
        BODY
    ))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "This project addresses these issues by building an Agentic AI-powered food delivery tracking "
        "system that allows users to interact naturally through a conversational interface — browsing "
        "restaurants, placing orders, tracking delivery status, raising complaints, and cancelling orders "
        "without navigating complex menus or waiting for human support.",
        BODY
    ))

    story.append(Spacer(1, 10))
    story.append(Paragraph("2. Solution & Features", H2))
    story.append(HRFlowable(width="100%", thickness=1, color=ORANGE, spaceAfter=8))

    story.append(Paragraph(
        "The solution is a Python Flask web application with an embedded Agentic AI engine that interprets "
        "user intent, selects appropriate tools, executes them, and formulates natural language responses. "
        "The agent operates on a Perception → Reasoning → Action → Response loop.",
        BODY
    ))
    story.append(Spacer(1, 8))

    features = [
        ["Feature", "Description"],
        ["🍴 Restaurant Browsing", "Browse all available restaurants with cuisine type, rating, and prep time."],
        ["📋 Menu Viewer", "View itemized menus with prices and categories for any restaurant."],
        ["🛒 Order Placement", "Place orders by specifying restaurant, items, and delivery address via chat."],
        ["📍 Real-Time Tracking", "Track order status through 7 progressive stages with ETA and agent info."],
        ["⏩ Status Simulation", "Advance order status for demonstration purposes (agentic demo tool)."],
        ["❌ Order Cancellation", "Cancel orders intelligently — blocked if the order is out for delivery."],
        ["📣 Complaint System", "Raise complaints with auto-generated ticket IDs and support SLA."],
        ["🧠 Intent Detection", "Agentic AI detects user intent and routes to the right tool automatically."],
    ]

    feat_table = Table(features, colWidths=[5.5 * cm, 10.5 * cm])
    feat_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), DARK),
        ("TEXTCOLOR",    (0, 0), (-1, 0), WHITE),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, -1), 11),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LGRAY, WHITE]),
        ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#ddddee")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 10),
        ("TOPPADDING",   (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 7),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(feat_table)
    story.append(PageBreak())


    # ══════════════════════════════════════════════
    # PAGE 3 — TECH STACK & ARCHITECTURE
    # ══════════════════════════════════════════════

    story.append(Paragraph("3. Tech Stack", H2))
    story.append(HRFlowable(width="100%", thickness=1, color=ORANGE, spaceAfter=8))

    tech = [
        ["Layer", "Technology", "Purpose"],
        ["Backend",       "Python 3.11 + Flask",         "Web server, REST API, session management"],
        ["AI Agent",      "Custom Python Agent Engine",   "Intent detection, tool selection, response generation"],
        ["Frontend",      "HTML5 + CSS3 + Vanilla JS",    "Chat UI, real-time updates, responsive layout"],
        ["Data Store",    "In-memory Python dict",         "Order and restaurant data (simulates a DB)"],
        ["Typography",    "Google Fonts (Syne + DM Sans)", "Distinctive, professional UI typography"],
        ["PDF Docs",      "ReportLab",                    "Automated capstone documentation generation"],
    ]

    tech_table = Table(tech, colWidths=[4 * cm, 5.5 * cm, 6.5 * cm])
    tech_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), ORANGE),
        ("TEXTCOLOR",    (0, 0), (-1, 0), WHITE),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, -1), 11),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LGRAY, WHITE]),
        ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#ddddee")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 10),
        ("TOPPADDING",   (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 7),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(tech_table)

    story.append(Spacer(1, 16))
    story.append(Paragraph("Agentic AI Architecture", H3))
    story.append(Paragraph(
        "The AI agent follows a four-phase loop that mirrors real-world agentic AI systems:",
        BODY
    ))
    story.append(Spacer(1, 8))

    arch = [
        ["Phase", "Description"],
        ["1. Perception",  "Receives raw user message as input from the chat interface."],
        ["2. Reasoning",   "Intent detection engine parses keywords and context to identify the user's goal."],
        ["3. Tool Use",    "Selects and executes the appropriate tool (e.g., get_order_status, place_order)."],
        ["4. Response",    "Formats tool output into a natural language reply with emojis and structure."],
    ]

    arch_table = Table(arch, colWidths=[4.5 * cm, 11.5 * cm])
    arch_table.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), DARK),
        ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 11),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.HexColor("#fff8f0"), WHITE]),
        ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#ddddee")),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(arch_table)

    story.append(Spacer(1, 16))
    story.append(Paragraph("Agent Tools Inventory", H3))
    tools_data = [
        ["Tool Name", "Trigger Words", "Returns"],
        ["list_restaurants",   "'restaurants', 'show me'",             "List of restaurants with metadata"],
        ["get_menu",           "'menu', 'items'",                       "Itemized menu with prices"],
        ["place_order",        "'place order', 'order now'",            "Order confirmation + ETA"],
        ["get_order_status",   "'track', 'status', 'where is'",         "Live order progress + agent info"],
        ["advance_order",      "'advance', 'next status'",              "Updated order stage (demo)"],
        ["cancel_order",       "'cancel'",                              "Cancellation confirmation / block"],
        ["raise_complaint",    "'complaint', 'issue', 'wrong'",         "Ticket ID + SLA response"],
    ]

    tools_table = Table(tools_data, colWidths=[4.5 * cm, 5.5 * cm, 6 * cm])
    tools_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), GREEN),
        ("TEXTCOLOR",    (0, 0), (-1, 0), DARK),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, -1), 10),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LGRAY, WHITE]),
        ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#ddddee")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("TOPPADDING",   (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(tools_table)
    story.append(PageBreak())


    # ══════════════════════════════════════════════
    # PAGE 4 — SCREENSHOTS & UNIQUE POINTS
    # ══════════════════════════════════════════════

    story.append(Paragraph("4. Screenshots", H2))
    story.append(HRFlowable(width="100%", thickness=1, color=ORANGE, spaceAfter=8))

    story.append(Paragraph(
        "The following wireframe descriptions represent the key UI screens of the application. "
        "Actual screenshots should be captured from the running application and inserted here "
        "before final submission.",
        SMALL
    ))
    story.append(Spacer(1, 10))

    screens = [
        ["Screen", "Description"],
        ["Welcome Screen",       "Dark-themed chat interface with welcome card, quick action chips, and FoodieBot branding."],
        ["Restaurant Listing",   "Bot response showing all restaurants with IDs, cuisine, rating, and prep time."],
        ["Menu View",            "Structured menu with item IDs, names, prices, and categories."],
        ["Order Placement",      "User chat placing order; bot responds with order ID, ETA, agent name, and total cost."],
        ["Order Tracking",       "Progress bar using emoji dots, step counter, and real-time ETA display."],
        ["Sidebar Orders Panel", "Left panel showing all active orders — clickable to auto-track."],
        ["Complaint Screen",     "Complaint submitted; bot returns ticket ID and support timeline."],
    ]

    scr_table = Table(screens, colWidths=[5 * cm, 11 * cm])
    scr_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), DARK),
        ("TEXTCOLOR",    (0, 0), (-1, 0), WHITE),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, -1), 11),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LGRAY, WHITE]),
        ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#ddddee")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 10),
        ("TOPPADDING",   (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 7),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(scr_table)

    story.append(Spacer(1, 16))
    story.append(Paragraph("5. Unique Points", H2))
    story.append(HRFlowable(width="100%", thickness=1, color=ORANGE, spaceAfter=8))

    unique_points = [
        ("🧠 True Agentic Loop",
         "The AI agent follows the full Perception → Reasoning → Tool Use → Response cycle, "
         "mirroring real agentic AI systems like LangChain agents or AutoGPT — without using "
         "any external AI API, making it fully self-contained and offline-capable."),
        ("🔧 Tool-Based Architecture",
         "Each capability (tracking, ordering, cancellation, complaint) is implemented as an "
         "independent, reusable tool function. The agent selects tools dynamically based on intent, "
         "not hardcoded if-else trees."),
        ("💬 Conversational UI",
         "Unlike typical food apps with button-based menus, FoodieBot uses a fully conversational "
         "interface, allowing users to interact in natural language — a key differentiator."),
        ("🔄 Real-Time Order Panel",
         "The sidebar auto-refreshes active orders every 10 seconds, with clickable order cards "
         "that auto-trigger tracking — simulating live order monitoring dashboards."),
        ("🛡️ Smart Cancellation Guard",
         "The cancel tool intelligently blocks cancellation once an order reaches 'Out for Delivery' "
         "status, replicating real business logic rules."),
    ]

    for title, body in unique_points:
        story.append(Paragraph(f"<b>{title}</b>", H3))
        story.append(Paragraph(body, BODY))
        story.append(Spacer(1, 6))

    story.append(PageBreak())


    # ══════════════════════════════════════════════
    # PAGE 5 — FUTURE IMPROVEMENTS & CONCLUSION
    # ══════════════════════════════════════════════

    story.append(Paragraph("6. Future Improvements", H2))
    story.append(HRFlowable(width="100%", thickness=1, color=ORANGE, spaceAfter=8))

    improvements = [
        ["#", "Improvement", "Impact"],
        ["1", "LLM Integration (Claude / GPT-4)",
         "Replace rule-based intent detection with a real LLM for free-form natural language understanding."],
        ["2", "Live GPS Tracking",
         "Integrate Google Maps API to show real-time delivery agent location on an interactive map."],
        ["3", "User Authentication",
         "Add login/signup with JWT tokens so users can access order history across sessions."],
        ["4", "Database Integration",
         "Replace in-memory dicts with PostgreSQL or MongoDB for persistent, scalable data storage."],
        ["5", "Push Notifications",
         "Implement WebSocket-based real-time push notifications for order status changes."],
        ["6", "Payment Gateway",
         "Integrate Razorpay or Stripe for real payment processing instead of mock totals."],
        ["7", "Ratings & Reviews",
         "Allow users to rate restaurants and delivery agents after order completion."],
        ["8", "Multi-language Support",
         "Extend the agent to detect and respond in Hindi, Tamil, or other regional languages."],
    ]

    imp_table = Table(improvements, colWidths=[0.8 * cm, 5 * cm, 10.2 * cm])
    imp_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), ORANGE),
        ("TEXTCOLOR",    (0, 0), (-1, 0), WHITE),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, -1), 11),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LGRAY, WHITE]),
        ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#ddddee")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("TOPPADDING",   (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 7),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ("ALIGN",        (0, 0), (0, -1), "CENTER"),
    ]))
    story.append(imp_table)

    story.append(Spacer(1, 20))
    story.append(Paragraph("7. Conclusion", H2))
    story.append(HRFlowable(width="100%", thickness=1, color=ORANGE, spaceAfter=8))
    story.append(Paragraph(
        "The Food Delivery Tracking System with Agentic AI is a complete, working demonstration "
        "of how intelligent agents can transform user experience in the food-tech domain. By combining "
        "a tool-based agentic architecture with a clean conversational interface, the project solves "
        "real-world problems — order visibility, complaint resolution, and intelligent cancellation — "
        "in a user-friendly and technically rigorous manner.",
        BODY
    ))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "The project is built entirely in Python with Flask and vanilla HTML/JS, keeping it "
        "lightweight, portable, and easy to demonstrate. It reflects the core principles of Agentic AI: "
        "autonomy, tool use, goal-directed behaviour, and adaptive reasoning — making it a strong "
        "showcase of the DTI Apprenticeship Agentic AI curriculum.",
        BODY
    ))

    story.append(Spacer(1, 20))

    # Final declaration box
    decl_data = [[Paragraph(
        "<b>Declaration:</b> This project is entirely my own work. I have not copied from any "
        "peer, senior, or internet source. I understand that plagiarism will result in zero marks.",
        SMALL
    )]]
    decl_table = Table(decl_data, colWidths=[PAGE_W - 2 * MARGIN])
    decl_table.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), colors.HexColor("#fff8f0")),
        ("BOX",           (0, 0), (-1, -1), 1, ORANGE),
        ("LEFTPADDING",   (0, 0), (-1, -1), 14),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 14),
        ("TOPPADDING",    (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(decl_table)

    # Build
    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"✅ PDF generated: {output_path}")


if __name__ == "__main__":
    build_pdf("/mnt/user-data/outputs/Capstone_Documentation_FoodDelivery.pdf")

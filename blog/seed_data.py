"""
Seed Data Script for MSS UEMK Blog Platform
Creates an admin user and sample content for demo purposes.
Run: python seed_data.py
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta
from backend.database import engine, async_session, Base
from backend.models import User, Blog, Event, Feature
from backend.auth import hash_password


SAMPLE_BLOGS = [
    {
        "title": "Getting Started with Azure Cloud for Students",
        "slug": "getting-started-azure-cloud-students",
        "excerpt": "A comprehensive guide to leveraging Azure's free student tier for building cloud-native applications, from setting up your first VM to deploying containerized apps.",
        "body": """<h2>Why Azure for Students?</h2>
<p>Microsoft Azure offers one of the most generous free tiers for students. With $100 in credits and access to 25+ always-free services, you can build production-grade applications without spending a dime.</p>
<h2>Setting Up Your Student Account</h2>
<p>Navigate to <strong>Azure for Students</strong> and sign up with your university email. You'll get instant access to the Azure portal with your credits already loaded.</p>
<h3>Key Services to Explore</h3>
<ul>
<li><strong>Azure App Service</strong> — Deploy web apps in seconds</li>
<li><strong>Azure Functions</strong> — Serverless computing for event-driven architectures</li>
<li><strong>Azure Cosmos DB</strong> — Globally distributed NoSQL database</li>
<li><strong>Azure AI Services</strong> — Pre-built AI models for vision, language, and speech</li>
</ul>
<blockquote>The cloud is not just about technology — it's about enabling innovation at scale. Start small, think big.</blockquote>
<h2>Your First Deployment</h2>
<p>Let's deploy a simple Python Flask app. First, create a new Azure App Service with the Python 3.11 runtime. Then connect your GitHub repository for continuous deployment. Every push to main will automatically deploy your latest code.</p>
<p>This is just the beginning. In future posts, we'll dive into Azure DevOps, Kubernetes, and building AI-powered applications.</p>""",
        "thumbnail": "",
        "category": "Cloud Computing",
        "author": "Arjun Mehta",
        "read_time": 8,
        "is_featured": True,
        "is_published": True,
    },
    {
        "title": "Building Intelligent Chatbots with Microsoft Bot Framework",
        "slug": "building-intelligent-chatbots-bot-framework",
        "excerpt": "Learn how to create conversational AI experiences using the Microsoft Bot Framework SDK, integrating with Teams, and leveraging Azure Cognitive Services.",
        "body": """<h2>The Rise of Conversational AI</h2>
<p>Chatbots have evolved from simple rule-based systems to sophisticated AI assistants capable of understanding context, sentiment, and intent. The Microsoft Bot Framework makes building these experiences accessible to every developer.</p>
<h2>Architecture Overview</h2>
<p>A modern chatbot built with the Bot Framework consists of three layers:</p>
<ul>
<li><strong>Channel Layer</strong> — Where users interact (Teams, Web, Slack)</li>
<li><strong>Bot Service</strong> — Your logic running on Azure</li>
<li><strong>AI Layer</strong> — Language understanding via LUIS or Azure OpenAI</li>
</ul>
<h3>Getting Started</h3>
<p>Install the Bot Framework SDK for Python and scaffold your first bot. The SDK provides dialog management, state handling, and channel adapters out of the box.</p>
<p>In our next workshop, we'll build a campus assistant bot that can answer questions about courses, events, and campus facilities.</p>""",
        "thumbnail": "",
        "category": "Artificial Intelligence",
        "author": "Priya Sharma",
        "read_time": 6,
        "is_featured": False,
        "is_published": True,
    },
    {
        "title": "Mastering TypeScript: A Guide for JavaScript Developers",
        "slug": "mastering-typescript-guide-javascript",
        "excerpt": "TypeScript has become the standard for large-scale JavaScript applications. This guide covers advanced types, generics, and patterns used by top engineering teams.",
        "body": """<h2>Why TypeScript?</h2>
<p>TypeScript adds static typing to JavaScript, catching errors at compile time rather than runtime. With its superior tooling support, IntelliSense, and refactoring capabilities, it's no wonder that TypeScript adoption has skyrocketed.</p>
<h2>Advanced Type Patterns</h2>
<p>Beyond basic types, TypeScript offers powerful constructs like:</p>
<ul>
<li><strong>Generics</strong> — Write reusable, type-safe functions and classes</li>
<li><strong>Mapped Types</strong> — Transform existing types programmatically</li>
<li><strong>Template Literal Types</strong> — Type-safe string manipulation</li>
<li><strong>Conditional Types</strong> — Types that depend on other types</li>
</ul>
<blockquote>TypeScript is not about restricting what you can do — it's about making what you do more predictable and maintainable.</blockquote>
<p>Start by enabling strict mode in your tsconfig.json. It might feel restrictive at first, but it will save you countless hours of debugging in production.</p>""",
        "thumbnail": "",
        "category": "Web Development",
        "author": "Rohan Das",
        "read_time": 7,
        "is_featured": False,
        "is_published": True,
    },
]

SAMPLE_EVENTS = [
    {
        "title": "HackUEM 2026: 48-Hour Innovation Sprint",
        "slug": "hackuem-2026-innovation-sprint",
        "excerpt": "Join the biggest hackathon at UEM Kolkata! Build solutions using Azure, GitHub Copilot, and Microsoft AI. Top prizes include Surface devices and Azure credits.",
        "body": """<h2>About HackUEM 2026</h2>
<p>HackUEM is the flagship hackathon organized by the Microsoft Student Society at UEM Kolkata. This year, we're bringing together 200+ developers, designers, and innovators for a 48-hour coding marathon.</p>
<h2>Tracks</h2>
<ul>
<li><strong>AI for Good</strong> — Build AI solutions that address social challenges</li>
<li><strong>Cloud Native</strong> — Design and deploy scalable cloud applications</li>
<li><strong>Future of Work</strong> — Create tools that transform how we collaborate</li>
</ul>
<h2>Prizes</h2>
<p>Grand Prize: Microsoft Surface Pro + $500 Azure Credits. Category winners receive Xbox controllers, JBL speakers, and exclusive Microsoft swag.</p>
<h2>Mentors</h2>
<p>Industry mentors from Microsoft, Google, and top startups will be available throughout the event to guide your team.</p>""",
        "thumbnail": "",
        "category": "Hackathon",
        "author": "MSS Team",
        "read_time": 4,
        "is_featured": True,
        "is_published": True,
        "event_date": datetime(2026, 4, 15, 9, 0),
        "event_location": "UEM Kolkata — Main Auditorium",
    },
    {
        "title": "Azure Fundamentals Workshop: AZ-900 Prep",
        "slug": "azure-fundamentals-workshop-az900",
        "excerpt": "A hands-on workshop to prepare for the Microsoft Azure Fundamentals (AZ-900) certification. Free for all MSS members with practice exams included.",
        "body": """<h2>Workshop Overview</h2>
<p>This intensive full-day workshop covers all the domains tested in the AZ-900 certification exam. Whether you're new to cloud computing or looking to validate your knowledge, this workshop is designed for you.</p>
<h2>What You'll Learn</h2>
<ul>
<li>Cloud computing concepts and deployment models</li>
<li>Azure services: Compute, Networking, Storage, and Databases</li>
<li>Azure management tools and governance</li>
<li>Pricing, SLAs, and lifecycle</li>
</ul>
<h2>What to Bring</h2>
<p>Bring your laptop with a browser. We'll provide Azure sandbox environments for all hands-on labs. No prior cloud experience required!</p>""",
        "thumbnail": "",
        "category": "Workshop",
        "author": "Sneha Roy",
        "read_time": 3,
        "is_featured": False,
        "is_published": True,
        "event_date": datetime(2026, 3, 28, 10, 0),
        "event_location": "UEM Kolkata — CS Lab 3",
    },
    {
        "title": "MSS Tech Talk: The Future of AI Agents",
        "slug": "mss-tech-talk-future-ai-agents",
        "excerpt": "An evening talk exploring autonomous AI agents, multi-agent architectures, and how they're reshaping software development in 2026 and beyond.",
        "body": """<h2>About the Talk</h2>
<p>AI agents are no longer science fiction. From GitHub Copilot to autonomous research assistants, agents are becoming integral to how we build and interact with software. Join us for a deep dive into this frontier.</p>
<h2>Topics Covered</h2>
<ul>
<li>What defines an AI Agent vs. a traditional LLM application</li>
<li>Agent architectures: ReAct, Chain-of-Thought, and Tool Use</li>
<li>Multi-agent collaboration patterns</li>
<li>Building your own agent with Semantic Kernel</li>
</ul>
<h2>Speaker</h2>
<p><strong>Dr. Ananya Chakraborty</strong> — AI Research Lead at a Microsoft Gold Partner. Published researcher in multi-agent systems with 10+ years of industry experience.</p>""",
        "thumbnail": "",
        "category": "Tech Talk",
        "author": "MSS Team",
        "read_time": 3,
        "is_featured": False,
        "is_published": True,
        "event_date": datetime(2026, 3, 20, 17, 30),
        "event_location": "UEM Kolkata — Seminar Hall B",
    },
]

SAMPLE_FEATURES = [
    {
        "title": "Project Spotlight: CampusAI — Smart Campus Assistant",
        "slug": "project-spotlight-campusai",
        "excerpt": "How our team built an AI-powered campus assistant using Azure OpenAI and Microsoft Teams, serving 2000+ students with instant answers to academic queries.",
        "body": """<h2>The Problem</h2>
<p>Students frequently have questions about exam schedules, assignment deadlines, faculty office hours, and campus events. The existing processes involved emailing multiple departments or searching through scattered WhatsApp groups.</p>
<h2>Our Solution: CampusAI</h2>
<p>CampusAI is a Teams-integrated chatbot powered by Azure OpenAI's GPT-4 model with RAG (Retrieval Augmented Generation). It ingests university documents, calendars, and announcements to provide accurate, contextual answers.</p>
<h3>Architecture</h3>
<ul>
<li><strong>Frontend</strong>: Microsoft Teams bot with Adaptive Cards</li>
<li><strong>Backend</strong>: Python FastAPI on Azure App Service</li>
<li><strong>AI</strong>: Azure OpenAI + Azure AI Search for RAG</li>
<li><strong>Data</strong>: Azure Cosmos DB for conversation history</li>
</ul>
<h2>Impact</h2>
<p>Since launch, CampusAI has handled <strong>15,000+ queries</strong> with a 94% satisfaction rate. It has reduced email queries to the administration by 60%.</p>
<blockquote>CampusAI isn't just a chatbot — it's proof that student-built technology can transform institutional efficiency.</blockquote>""",
        "thumbnail": "",
        "category": "Project Spotlight",
        "author": "Team CampusAI",
        "read_time": 6,
        "is_featured": True,
        "is_published": True,
    },
    {
        "title": "Member Achievement: Kavita Wins Microsoft Imagine Cup Regional",
        "slug": "kavita-wins-imagine-cup-regional",
        "excerpt": "MSS member Kavita Nair and her team won the Imagine Cup India Regional Finals with their accessibility-focused app, ConvoSign, advancing to the World Finals.",
        "body": """<h2>ConvoSign: Breaking Communication Barriers</h2>
<p>Kavita Nair, a 3rd-year CSE student and active MSS member, led her team to victory at the Microsoft Imagine Cup India Regional Finals. Their app, <strong>ConvoSign</strong>, uses Azure Computer Vision and custom ML models to translate Indian Sign Language to text and speech in real-time.</p>
<h2>The Journey</h2>
<p>The team spent 6 months developing ConvoSign, iterating through multiple ML model architectures before settling on a Vision Transformer approach that achieved 97% accuracy on their custom dataset of 50,000+ sign gestures.</p>
<h2>What's Next</h2>
<p>Kavita and team are now preparing for the <strong>Imagine Cup World Finals</strong> in Seattle. They're expanding their model to support multiple regional sign languages and adding real-time video call integration.</p>
<blockquote>Technology should be an equalizer. ConvoSign is our contribution to making communication accessible for everyone. — Kavita Nair</blockquote>""",
        "thumbnail": "",
        "category": "Achievement",
        "author": "MSS Team",
        "read_time": 5,
        "is_featured": False,
        "is_published": True,
    },
    {
        "title": "Inside MSS: How We Grew from 20 to 500 Members",
        "slug": "inside-mss-growth-story",
        "excerpt": "The story of how Microsoft Student Society UEMK grew from a small study group to one of the most active tech communities on campus, and the lessons we learned.",
        "body": """<h2>The Beginning</h2>
<p>MSS UEMK started in 2022 with just 20 students who shared a common interest in Microsoft technologies. We held our first study group sessions in a small classroom, going through Azure documentation and building toy projects.</p>
<h2>The Growth Formula</h2>
<ul>
<li><strong>Consistency</strong> — Weekly tech talks and bi-weekly workshops, rain or shine</li>
<li><strong>Community First</strong> — We focused on helping members learn, not just organizing events</li>
<li><strong>Real Projects</strong> — Every member works on at least one team project per semester</li>
<li><strong>Industry Connect</strong> — Regular sessions with Microsoft MVPs and industry professionals</li>
</ul>
<h2>Today</h2>
<p>We are now <strong>500+ members</strong> strong, with alumni working at Microsoft, Google, Amazon, and top startups. Our members have collectively earned 200+ Microsoft certifications and won 15+ hackathons.</p>
<h2>Looking Forward</h2>
<p>Our mission remains the same: Build. Innovate. Collaborate. Lead. We're launching new verticals in AI/ML, Cloud Architecture, and Open Source contributions in 2026.</p>""",
        "thumbnail": "",
        "category": "Community",
        "author": "MSS Leadership",
        "read_time": 5,
        "is_featured": False,
        "is_published": True,
    },
]


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db:
        # Check if admin exists
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.username == "admin"))
        if not result.scalar_one_or_none():
            admin = User(
                username="admin",
                password_hash=hash_password("admin123"),
                created_at=datetime.utcnow(),
            )
            db.add(admin)
            print("[+] Admin user created (username: admin, password: admin123)")
        else:
            print("[=] Admin user already exists")

        # Seed blogs
        for i, blog_data in enumerate(SAMPLE_BLOGS):
            result = await db.execute(select(Blog).where(Blog.slug == blog_data["slug"]))
            if not result.scalar_one_or_none():
                blog_data["publish_date"] = datetime.utcnow() - timedelta(days=(len(SAMPLE_BLOGS) - i) * 3)
                blog_data["created_at"] = blog_data["publish_date"]
                blog_data["updated_at"] = blog_data["publish_date"]
                db.add(Blog(**blog_data))
                print(f"[+] Blog created: {blog_data['title']}")
            else:
                print(f"[=] Blog exists: {blog_data['title']}")

        # Seed events
        for i, event_data in enumerate(SAMPLE_EVENTS):
            result = await db.execute(select(Event).where(Event.slug == event_data["slug"]))
            if not result.scalar_one_or_none():
                event_data["publish_date"] = datetime.utcnow() - timedelta(days=(len(SAMPLE_EVENTS) - i) * 2)
                event_data["created_at"] = event_data["publish_date"]
                event_data["updated_at"] = event_data["publish_date"]
                db.add(Event(**event_data))
                print(f"[+] Event created: {event_data['title']}")
            else:
                print(f"[=] Event exists: {event_data['title']}")

        # Seed features
        for i, feature_data in enumerate(SAMPLE_FEATURES):
            result = await db.execute(select(Feature).where(Feature.slug == feature_data["slug"]))
            if not result.scalar_one_or_none():
                feature_data["publish_date"] = datetime.utcnow() - timedelta(days=(len(SAMPLE_FEATURES) - i) * 4)
                feature_data["created_at"] = feature_data["publish_date"]
                feature_data["updated_at"] = feature_data["publish_date"]
                db.add(Feature(**feature_data))
                print(f"[+] Feature created: {feature_data['title']}")
            else:
                print(f"[=] Feature exists: {feature_data['title']}")

        await db.commit()
        print("\nSeed complete! Start the server with:")
        print("   python -m uvicorn backend.app:app --reload --port 8000")


if __name__ == "__main__":
    asyncio.run(seed())

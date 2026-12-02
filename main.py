"""CivicCare AI - agent-only command-line prototype.
No web app, backend server, REST API, or database. Uses local demo data.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any


# ------------------------------ Demo data ------------------------------------
# These are illustrative records, NOT verified real facilities or live reports.
FACILITIES = [
    {"name": " Community Health Centre", "type": "government clinic", "area": "sample area", "services": ["general checkup", "vaccination", "maternal care"], "note": " record; verify address and hours locally."},
    {"name": " District Hospital", "type": "hospital", "area": "sample district", "services": ["emergency", "general medicine", "laboratory"], "note": " record; verify address and hours locally."},
    {"name": " Primary Health Centre", "type": "government health centre", "area": "sample village", "services": ["primary care", "child health", "basic medicines"], "note": "record; verify address and hours locally."},
]

SAMPLE_REPORTS = [
    {"id": "CC-1001", "category": "garbage", "location": "sample market", "description": "Garbage pile near the market entrance", "status": "Open"},
    {"id": "CC-1002", "category": "sewage", "location": "sample lane 2", "description": "Sewage water overflowing on road", "status": "In progress"},
]


@dataclass
class ToolResult:
    name: str
    data: Any


class CivicCareAgent:
    def __init__(self) -> None:
        self.reports = [dict(r) for r in SAMPLE_REPORTS]
        self.next_report_number = 2001

    # ---------------------------- Tool functions ----------------------------
    def search_health_resources(self, user_text: str) -> ToolResult:
        """Search local demo facility records using keywords."""
        words = set(re.findall(r"[a-zA-Z]+", user_text.lower()))
        matches = []
        for facility in FACILITIES:
            searchable = " ".join([facility["name"], facility["type"], facility["area"], *facility["services"]]).lower()
            if any(word in searchable for word in words if len(word) > 2):
                matches.append(facility)
        # If no keyword match, show all demo resources to explain the available tool.
        if not matches:
            matches = FACILITIES[:]
        return ToolResult("search_health_resources", matches)

    def classify_environment_issue(self, text: str) -> ToolResult:
        text = text.lower()
        rules = {
            "sewage": ["sewage", "drain", "drainage", "overflow", "dirty water", "gutter"],
            "garbage": ["garbage", "trash", "waste", "rubbish", "dump", "litter", "kachra"],
            "water pollution": ["water pollution", "contaminated water", "polluted water", "river", "pond"],
            "air pollution": ["air pollution", "smoke", "dust", "burning", "smog"],
            "road damage": ["pothole", "broken road", "road damage", "road is damaged", "sadak"],
            "traffic signal": ["traffic light", "signal", "traffic signal"],
        }
        for category, keywords in rules.items():
            if any(keyword in text for keyword in keywords):
                return ToolResult("classify_environment_issue", category)
        return ToolResult("classify_environment_issue", "general civic issue")

    def estimate_severity(self, text: str) -> ToolResult:
        text = text.lower()
        high = ["injury", "accident", "dangerous", "fire", "hospital", "blocked entire", "people falling", "urgent", "emergency"]
        medium = ["overflow", "bad smell", "spreading", "many people", "large", "several days", "stagnant"]
        if any(word in text for word in high):
            level = "High"
        elif any(word in text for word in medium):
            level = "Medium"
        else:
            level = "Low"
        return ToolResult("estimate_severity", level)

    @staticmethod
    def normalize_location(location: str) -> str:
        return re.sub(r"[^a-z0-9 ]", "", location.lower()).strip()

    def find_similar_reports(self, category: str, location: str) -> ToolResult:
        normalized = self.normalize_location(location)
        matches = []
        for report in self.reports:
            same_category = report["category"] == category
            old_location = self.normalize_location(report["location"])
            similar_location = normalized and (normalized in old_location or old_location in normalized)
            if same_category and similar_location:
                matches.append(report)
        return ToolResult("find_similar_reports", matches)

    def create_demo_report(self, category: str, location: str, description: str, severity: str) -> ToolResult:
        report_id = f"CC-{self.next_report_number}"
        self.next_report_number += 1
        report = {
            "id": report_id,
            "category": category,
            "location": location,
            "description": description,
            "severity": severity,
            "status": "Open (local demo only)",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.reports.append(report)
        return ToolResult("create_demo_report", report)

    def get_report_status(self, report_id: str) -> ToolResult:
        report_id = report_id.upper().strip()
        for report in self.reports:
            if report["id"].upper() == report_id:
                return ToolResult("get_report_status", report)
        return ToolResult("get_report_status", None)

    # ----------------------------- Agent logic ------------------------------
    @staticmethod
    def print_action(message: str) -> None:
        print(f"\n  [Agent] {message}")

    @staticmethod
    def print_tool(result: ToolResult) -> None:
        print(f"  [Tool: {result.name}] completed")

    def healthcare_chat(self) -> None:
        print("\nHealthcare Access Agent (type 'back' to return)")
        print("Ask about finding health resources, clinics, hospitals, or next steps.")
        while True:
            query = input("\nYou: ").strip()
            if query.lower() in {"back", "exit", "quit"}:
                return
            if not query:
                continue

            if any(word in query.lower() for word in ["chest pain", "can't breathe", "cannot breathe", "unconscious", "severe bleeding", "overdose"]):
                self.print_action("This may be an emergency. I will not delay with a resource search.")
                print("  If someone is in immediate danger in India, call 112 or go to the nearest emergency department.")
                print("  I cannot diagnose or prescribe. If safe, ask a nearby person to help.")
                continue

            self.print_action("I understood this as a request for healthcare access information.")
            result = self.search_health_resources(query)
            self.print_tool(result)
            print("\n  Demo resources (not live/verified listings):")
            for item in result.data:
                print(f"   • {item['name']} — {item['type']} ({item['area']})")
                print(f"     Services: {', '.join(item['services'])}")
                print(f"     Note: {item['note']}")
            print("\n  [Agent] Next step: tell me your area and the type of service you need so I can narrow the demo search.")
            print("  Safety: I can share general information, but I cannot diagnose, prescribe, or confirm live availability.")

    def environment_chat(self) -> None:
        print("\nEnvironmental Problem-Solving Agent (type 'back' to return)")
        print("Describe an issue and include its location, e.g. 'garbage pile near Sample Market'.")
        while True:
            query = input("\nYou: ").strip()
            if query.lower() in {"back", "exit", "quit"}:
                return
            if not query:
                continue

            if query.lower().startswith("status "):
                report_id = query.split(maxsplit=1)[1]
                self.print_action(f"Checking local demo report {report_id}.")
                result = self.get_report_status(report_id)
                self.print_tool(result)
                if result.data:
                    print(f"  ID: {result.data['id']} | Status: {result.data['status']}")
                    print(f"  Location: {result.data['location']} | Category: {result.data['category']}")
                else:
                    print("  I couldn't find that ID in this session's demo reports.")
                continue

            self.print_action("I will classify the issue, estimate severity, and check for a similar report.")
            category_result = self.classify_environment_issue(query)
            severity_result = self.estimate_severity(query)
            self.print_tool(category_result)
            self.print_tool(severity_result)
            category = category_result.data
            severity = severity_result.data

            location = self.extract_location(query)
            if not location:
                location = input("  Agent: What is the exact area/landmark? ").strip() or "Location not provided"

            duplicate_result = self.find_similar_reports(category, location)
            self.print_tool(duplicate_result)
            print(f"\n  Issue type: {category}")
            print(f"  Estimated severity: {severity}")
            if duplicate_result.data:
                print("  Similar demo report(s) found:")
                for report in duplicate_result.data:
                    print(f"   • {report['id']} — {report['status']} at {report['location']}")
                print("  [Agent] Consider adding details to the existing complaint instead of creating a duplicate.")
            else:
                print("  No similar report found in the small local demo list.")
                create = input("  Agent: Create a local demo tracking record? (y/n): ").strip().lower()
                if create == "y":
                    result = self.create_demo_report(category, location, query, severity)
                    self.print_tool(result)
                    print(f"  Created local demo ID: {result.data['id']}")
                    print("  This was NOT submitted to any government authority; it exists only while this program runs.")

            authority = self.suggest_authority(category)
            print(f"\n  Suggested responsible office: {authority}")
            print("  Suggested next steps:")
            for step in self.action_plan(category, severity):
                print(f"   • {step}")
            print("  [Agent] I can check a demo tracking ID by typing: status CC-2001")

    @staticmethod
    def extract_location(text: str) -> str:
        # Simple heuristic for this starter: look for a location after common prepositions.
        patterns = [r"\bnear\s+(.+)$", r"\bat\s+(.+)$", r"\bin\s+(.+)$", r"\bon\s+(.+)$"]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                location = match.group(1).strip(" .,!?")
                # Remove trailing issue descriptions if the phrase is very long.
                return location[:100]
        return ""

    @staticmethod
    def suggest_authority(category: str) -> str:
        mapping = {
            "garbage": "municipal sanitation / solid-waste department",
            "sewage": "municipal drainage / sewerage department",
            "water pollution": "municipal water department and local pollution-control authority",
            "air pollution": "local pollution-control authority / municipal enforcement",
            "road damage": "municipal road maintenance or public works department",
            "traffic signal": "traffic police / municipal traffic engineering department",
        }
        return mapping.get(category, "municipal grievance cell or local civic body")

    @staticmethod
    def action_plan(category: str, severity: str) -> list[str]:
        steps = [
            "Record the exact location, date/time, and a short factual description.",
            "If safe, take a photo from a public place; avoid entering hazardous areas.",
            "Submit the issue through the official local civic grievance channel and keep its receipt/ID.",
        ]
        if severity == "High":
            steps.insert(0, "Keep people away from immediate danger and contact the relevant emergency/local authority promptly.")
        if category == "sewage":
            steps.append("Avoid contact with sewage water and keep children/pets away.")
        elif category == "air pollution":
            steps.append("Avoid breathing smoke directly; report active burning to the appropriate local authority.")
        elif category == "road damage":
            steps.append("Warn others only if it is safe; do not stand in traffic to mark the hazard.")
        return steps


def main() -> None:
    agent = CivicCareAgent()
    print("=" * 58)
    print("              CivicCare AI - Agent Prototype")
    print("=" * 58)
    print("Local demo only | No website | No server | No database | No API")
    while True:
        print("\nChoose an agent:")
        print("  1. Healthcare Access Agent")
        print("  2. Environmental Problem-Solving Agent")
        print("  3. Exit")
        choice = input("Select (1/2/3): ").strip()
        if choice == "1":
            agent.healthcare_chat()
        elif choice == "2":
            agent.environment_chat()
        elif choice == "3":
            print("CivicCare AI closed. Take care!")
            break
        else:
            print("Please choose 1, 2, or 3.")


if __name__ == "__main__":
    main()

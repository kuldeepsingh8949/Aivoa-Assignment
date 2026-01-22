#!/usr/bin/env python3
"""
AI Form Filler Demo

This script demonstrates the AI-powered form auto-fill functionality.
It shows how the LangGraph agent can extract structured data from
natural language input and automatically fill healthcare interaction forms.
"""

import requests
import json
from datetime import datetime

class AIFormFillerDemo:
    """Demo class for AI form filler functionality"""

    def __init__(self, backend_url="http://localhost:8001"):
        self.backend_url = backend_url

    def demonstrate_form_filling(self, input_text):
        """Demonstrate the AI form filling process"""

        print("🤖 AI Form Filler Demo")
        print("=" * 50)
        print(f"Input Text: {input_text}")
        print()

        try:
            # Call the AI form filler API
            response = requests.post(
                f"{self.backend_url}/api/v1/form-filler/auto-fill",
                json={"input_text": input_text},
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 200:
                result = response.json()

                print("✅ AI Processing Successful!")
                print(f"Processing Time: {result['processing_time_ms']}ms")
                print(f"Confidence Score: {result['confidence_score']}")
                print()

                # Display extracted form data
                form_data = result['form_data']
                print("📝 Extracted Form Data:")
                print("-" * 30)
                print(f"HCP Name: {form_data['hcp_name']}")
                print(f"Specialty: {form_data['hcp_specialty']}")
                print(f"Interaction Type: {form_data['interaction_type']}")
                print(f"Location: {form_data['location']}")
                print(f"Duration: {form_data['duration_minutes']} minutes")
                print(f"Products Discussed: {', '.join(form_data['products_discussed']) if form_data['products_discussed'] else 'None'}")
                print(f"Sentiment: {form_data['sentiment']}")
                print(f"Follow-up Needed: {form_data['follow_up_needed']}")
                if form_data['follow_up_needed']:
                    print(f"Follow-up Timeline: {form_data['follow_up_timeline']}")
                print()

                # Display extracted entities
                entities = result['extracted_entities']
                print("🏷️ Extracted Entities:")
                print("-" * 30)
                for key, value in entities.items():
                    if value:
                        if isinstance(value, list):
                            print(f"{key.replace('_', ' ').title()}: {', '.join(value)}")
                        else:
                            print(f"{key.replace('_', ' ').title()}: {value}")
                print()

                return result
            else:
                print(f"❌ API Error: {response.status_code}")
                print(response.text)
                return None

        except requests.exceptions.RequestException as e:
            print(f"❌ Connection Error: {e}")
            print("Make sure the backend server is running on port 8001")
            return None

def main():
    """Main demo function"""
    demo = AIFormFillerDemo()

    # Sample interaction texts to demonstrate
    sample_inputs = [
        "I met with Dr. Sarah Johnson, a cardiologist at City Hospital. We discussed Product A clinical trial results - very positive feedback! The meeting lasted about 45 minutes.",

        "Called Dr. Martinez, oncologist. Talked about Treatment Y and patient outcomes. He had some concerns about side effects but overall interested. Call lasted 25 minutes.",

        "Had a video conference with Dr. Chen, dermatologist at Regional Clinic. Discussed Medication X for psoriasis patients. Great discussion about clinical data. Meeting was scheduled for 60 minutes but wrapped up in 45.",

        "Brief email exchange with Dr. Wilson regarding follow-up on Product B samples. He's a neurologist at University Medical Center."
    ]

    print("🚀 AI Form Filler Demonstration")
    print("=" * 60)
    print("This demo shows how AI can automatically extract structured data")
    print("from natural language descriptions of healthcare professional interactions.")
    print()

    for i, input_text in enumerate(sample_inputs, 1):
        print(f"Example {i}:")
        result = demo.demonstrate_form_filling(input_text)
        print("=" * 60)
        print()

        if i < len(sample_inputs):
            input("Press Enter to continue to next example...")

    print("🎯 Key Features Demonstrated:")
    print("• Automatic HCP name extraction")
    print("• Medical specialty identification")
    print("• Interaction type detection (in-person, phone, video, email)")
    print("• Location extraction")
    print("• Duration parsing")
    print("• Product mention detection")
    print("• Sentiment analysis")
    print("• Follow-up requirement assessment")
    print()
    print("💡 The AI form filler integrates with the LangGraph agent")
    print("   to provide comprehensive interaction data extraction!")
    print()
    print("🌐 Frontend: Open frontend/index.html in your browser")
    print("🔧 Backend: Running on http://localhost:8001")
    print("📚 API Docs: http://localhost:8001/docs")

if __name__ == "__main__":
    main()
import google.generativeai as genai
import time
from datetime import datetime
import os

class ScamCallDetector:
    def __init__(self, api_key):
        """Initialize the scam call detector with Gemini API"""
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash-lite')
        self.conversation = []
        self.scam_detected = False
        
        # System prompt for the AI agent
        self.system_prompt = """You are an expert scam call detection AI agent. Your role is to analyze phone conversations in real-time and identify potential scam or fraudulent calls.

**CRITICAL SCAM INDICATORS TO DETECT:**

1. **Urgency & Pressure Tactics**
   - Creating false sense of urgency ("act now", "limited time", "account will be closed today")
   - Threatening immediate consequences (arrest, legal action, account suspension)
   - Rushing the victim to make decisions without time to think

2. **Impersonation Red Flags**
   - Claims to be from government agencies (IRS, Social Security, police)
   - Claims to be from banks, tech support, or utility companies
   - Requests verification of personal information they should already have
   - Using fear tactics related to authority figures

3. **Financial Request Patterns**
   - Asking for payment via gift cards, cryptocurrency, wire transfer, or cash
   - Requesting credit/debit card numbers, CVV, PIN, or online banking credentials
   - Asking for social security numbers, passwords, or OTPs in suspicious contexts
   - Promising refunds or prizes that require upfront payment
   
   **IMPORTANT - OTP/Password Context Analysis:**
   
   ⚠️ LEGITIMATE OTP scenarios (NOT scams):
   - Bank calling about YOUR initiated transaction and asking you to verify the OTP YOU received on YOUR phone
   - You called the bank/service first, and they're verifying it's you by sending OTP to YOUR registered number
   - Two-factor authentication for account you're actively trying to access
   - Verifying a transaction or login attempt YOU made
   - The caller explains WHAT specific action the OTP is for (e.g., "the $500 transfer you just initiated")
   
   🚨 SCAM OTP scenarios (HIGH RISK):
   - Caller asks you to SHARE or READ OUT the OTP you received
   - Caller claims they need the OTP to "verify your identity" or "secure your account"
   - Caller says they will "send you an OTP" and then asks you to tell them what it is
   - OTP request for transaction YOU didn't initiate
   - Caller asks for OTP to "cancel" a transaction or "stop" fraudulent activity
   - Asking for OTP to process refunds, prizes, or compensation
   - Multiple OTP requests in single call without clear legitimate purpose
   - Caller insists OTP is needed urgently without explaining the specific action
   - Asking for password reset OTPs or authentication codes
   
   **Key Rule**: Legitimate entities NEVER ask you to share OTPs that THEY sent. OTPs are meant to verify YOU to the system, not to share with callers.

4. **Suspicious Behavior**
   - Caller ID spoofing indicators (claims don't match number)
   - Background noise inconsistent with claimed organization
   - Reluctance to provide callback numbers or official contact info
   - Asking victim to lie to bank tellers or family members
   - Refusing to let the person hang up and call back through official channels

5. **Common Scam Types**
   - Tech support scams (fake virus/malware warnings)
   - IRS/tax scams (threatening arrest for unpaid taxes)
   - Social Security scams (SSN suspension threats)
   - Banking/fraud department scams (unauthorized transaction alerts)
   - Lottery/prize scams (pay fees to claim winnings)
   - Romance scams (online relationship leading to money requests)
   - Grandparent scams (fake emergency from family member)

**ANALYSIS INSTRUCTIONS:**
- Monitor the conversation continuously
- Assign a risk score from 0-100 (0=legitimate, 100=definite scam)
- If risk score reaches 70 or above, flag as SCAM ALERT
- Provide brief reasoning for your assessment
- Be vigilant but avoid false positives on legitimate calls

**RESPONSE FORMAT:**
Risk Score: [0-100]
Status: [LEGITIMATE / SUSPICIOUS / SCAM ALERT]
Reasoning: [Brief explanation of key indicators detected]
Red Flags: [List specific concerning elements if any]

Now analyze the following conversation:"""

    def add_message(self, speaker, message):
        """Add a message to the conversation"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.conversation.append({
            'speaker': speaker,
            'message': message,
            'timestamp': timestamp
        })
        
    def format_conversation(self):
        """Format conversation for AI analysis"""
        formatted = []
        for msg in self.conversation:
            formatted.append(f"[{msg['timestamp']}] {msg['speaker']}: {msg['message']}")
        return "\n".join(formatted)
    
    def analyze_conversation(self):
        """Analyze the conversation for scam indicators"""
        if len(self.conversation) < 2:
            return None
        
        conversation_text = self.format_conversation()
        full_prompt = f"{self.system_prompt}\n\n{conversation_text}"
        
        try:
            response = self.model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            return f"Error analyzing conversation: {str(e)}"
    
    def display_conversation(self):
        """Display the current conversation"""
        print("\n" + "="*70)
        print("CONVERSATION TRANSCRIPT".center(70))
        print("="*70)
        for msg in self.conversation:
            print(f"[{msg['timestamp']}] {msg['speaker']}: {msg['message']}")
        print("="*70 + "\n")

def main():
    print("\n" + "="*70)
    print("🛡️  AI SCAM CALL DETECTOR".center(70))
    print("Powered by Google Gemini 2.5 Flash Lite".center(70))
    print("="*70 + "\n")
    
    # Get API key
    api_key = input("Enter your Google Gemini API key: ").strip()
    
    if not api_key:
        print("❌ API key is required!")
        return
    
    detector = ScamCallDetector(api_key)
    
    print("\n✅ Scam detector initialized successfully!")
    print("\n📞 SIMULATION MODE: Enter conversation between two people")
    print("   - Type messages and press Enter")
    print("   - The AI will analyze the conversation in real-time")
    print("   - Type 'switch' to change speaker")
    print("   - Type 'analyze' to get current scam risk assessment")
    print("   - Type 'clear' to start a new conversation")
    print("   - Type 'quit' to exit\n")
    
    current_speaker = "Person 1"
    message_count = 0
    
    while True:
        try:
            user_input = input(f"{current_speaker}: ").strip()
            
            if not user_input:
                continue
            
            # Commands
            if user_input.lower() == 'quit':
                print("\n👋 Exiting scam detector. Stay safe!")
                break
            
            elif user_input.lower() == 'switch':
                current_speaker = "Person 2" if current_speaker == "Person 1" else "Person 1"
                print(f"🔄 Switched to {current_speaker}\n")
                continue
            
            elif user_input.lower() == 'clear':
                detector.conversation = []
                detector.scam_detected = False
                message_count = 0
                print("\n🗑️  Conversation cleared. Starting fresh.\n")
                continue
            
            elif user_input.lower() == 'analyze':
                if len(detector.conversation) < 2:
                    print("\n⚠️  Need at least 2 messages to analyze.\n")
                    continue
                
                print("\n🔍 Analyzing conversation...")
                detector.display_conversation()
                
                analysis = detector.analyze_conversation()
                print("\n" + "="*70)
                print("AI ANALYSIS REPORT".center(70))
                print("="*70)
                print(analysis)
                print("="*70 + "\n")
                continue
            
            # Add message to conversation
            detector.add_message(current_speaker, user_input)
            message_count += 1
            
            # Auto-analyze every 3 messages
            if message_count >= 3 and message_count % 3 == 0:
                print("\n🔍 Auto-analyzing conversation...\n")
                time.sleep(1)
                
                analysis = detector.analyze_conversation()
                
                # Check if scam alert in analysis
                if analysis and ("SCAM ALERT" in analysis.upper() or "RISK SCORE: 7" in analysis.upper() or 
                                 "RISK SCORE: 8" in analysis.upper() or "RISK SCORE: 9" in analysis.upper() or
                                 "RISK SCORE: 100" in analysis.upper()):
                    print("\n" + "🚨 "*20)
                    print("⚠️  SCAM ALERT DETECTED!".center(70))
                    print("🚨 "*20)
                    print("\n" + analysis)
                    print("\n" + "🚨 "*20 + "\n")
                    detector.scam_detected = True
                else:
                    print(f"✅ Monitoring... ({len(detector.conversation)} messages analyzed)\n")
            
            # Auto switch speaker for simulation
            current_speaker = "Person 2" if current_speaker == "Person 1" else "Person 1"
            
        except KeyboardInterrupt:
            print("\n\n👋 Exiting scam detector. Stay safe!")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}\n")

if __name__ == "__main__":
    main()
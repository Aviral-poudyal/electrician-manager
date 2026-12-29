import re
import random
from datetime import datetime

class ChatbotIntentHandler:
    """
    AI Assistant with App Knowledge Base
    """
    
    def __init__(self):
        self.intents = {
            # ========== CUSTOMER GUIDANCE ==========
            
            'customer_guide': {
                'patterns': [r'customer guide|customer guidance|customer help|customer tips|customer lai guidance'],
                'responses': [
                    """👤 **Complete Customer Guide**

📝 **How to Request Service:**
1. Login to your account
2. Click 'New Request'
3. Select priority: Emergency/Urgent/Normal
4. Mark your location on the map
5. Describe your problem
6. Click 'Submit'

📍 **Track Your Request:**
1. Go to 'My Requests'
2. Click on your request
3. See real-time status updates

⭐ **Rate Electrician:**
1. After job completion
2. Go to 'My Requests'
3. Click 'Rate' button
4. Choose stars & write review

💰 **Payment:**
• Cash - Pay directly to electrician
• eSewa - Online payment
• Khalti - Online payment

❌ **Cancel Request:**
• Only when status is 'Pending'
• Cannot cancel after assigned

📞 **Need Help?** Contact support anytime!"""
                ]
            },
            
            'customer_problems': {
                'patterns': [r'customer problem|customer issue|customer face problem|customer lai problem|customer problem solution'],
                'responses': [
                    """⚠️ **Common Customer Problems & Solutions**

**1. Electrician Not Arriving**
✅ What to do:
• Check request status in 'My Requests'
• Contact electrician directly
• If delayed, request support

**2. Poor Service Quality**
✅ What to do:
• Rate honestly (1-5 stars)
• Share detailed feedback
• Report to support team

**3. Price Disagreement**
✅ What to do:
• Check fixed pricing (Rs 300/600/1000)
• Extra charges must be approved
• Contact support if unfair

**4. Cancellation Issues**
✅ What to do:
• Cancel only when 'Pending'
• Cannot cancel after assignment
• Contact support for help

**5. Payment Problems**
✅ What to do:
• Pay only after job completion
• Get payment receipt
• Contact support for issues

💡 **Pro Tip:** Always communicate clearly with your electrician!"""
                ]
            },
            
            'electrician_guide': {
                'patterns': [r'electrician guide|electrician guidance|electrician help|electrician tips|electrician lai guidance'],
                'responses': [
                    """🔧 **Complete Electrician Guide**

📝 **How to Get Work:**
1. Keep your location updated
2. Check 'Live Feed' regularly
3. Accept jobs within 10km
4. Respond quickly to requests

📍 **During Job:**
1. Mark 'Enroute' when leaving
2. Mark 'Working' when starting
3. Update status regularly
4. Add extra charges if needed

💰 **Earnings:**
• Get paid per job
• Add extra charges for parts/labour
• Track total earnings in dashboard

⭐ **Get Good Ratings:**
1. Arrive on time
2. Professional behavior
3. Quality work
4. Clear communication

❌ **Cancellation:**
• Only when 'Assigned'
• Must provide reason
• Don't cancel after 'Enroute'

💡 **Pro Tips:**
• Always update location
• Keep customers informed
• Maintain good ratings
• Accept suitable jobs only"""
                ]
            },
            
            'electrician_problems': {
                'patterns': [r'electrician problem|electrician issue|electrician face problem|electrician lai problem|electrician problem solution'],
                'responses': [
                    """⚠️ **Common Electrician Problems & Solutions**

**1. No Jobs Available**
✅ What to do:
• Update your location
• Check 'Live Feed' regularly
• Accept jobs quickly
• Maintain good ratings

**2. Customer Doesn't Respond**
✅ What to do:
• Call customer directly
• Send message through app
• Wait 15 minutes
• Contact support if needed

**3. Payment Delay**
✅ What to do:
• Cash: Get payment immediately
• Online: Track in dashboard
• Contact support for issues
• Keep payment records

**4. Poor Ratings**
✅ What to do:
• Review customer feedback
• Improve service quality
• Communicate better
• Provide professional service

**5. Job Cancellation**
✅ What to do:
• Only cancel when 'Assigned'
• Provide valid reason
• Notify customer
• Don't cancel after 'Enroute'

💡 **Pro Tip:** Communication is key! Keep customers updated at all times."""
                ]
            },
            
            'customer_scenarios': {
                'patterns': [r'customer scenario|customer situation|customer case|customer lai kasto hunxa'],
                'responses': [
                    """📋 **Customer Scenarios & Solutions**

🏠 **Homeowner Scenarios:**

**1. Emergency Power Outage at Night**
• Action: Book Emergency (Rs 1000)
• Electrician arrives: 2-4 hours
• ✅ Do: Turn off main MCB
• ❌ Don't: Touch wires with wet hands

**2. Flickering Lights**
• Action: Book Normal (Rs 300)
• Electrician arrives: 3-5 days
• ✅ Do: Check bulbs first
• ❌ Don't: Ignore the problem

**3. New House Wiring**
• Action: Book Urgent (Rs 600)
• Electrician arrives: 24-48 hours
• ✅ Do: Get proper quotation
• ❌ Don't: Do wiring yourself

🏢 **Business Scenarios:**

**1. Office Power Issue**
• Action: Book Urgent (Rs 600)
• Electrician arrives: 24-48 hours
• ✅ Do: Backup important data
• ❌ Don't: Risk electrical safety

**2. Shop Power Cut**
• Action: Book Emergency (Rs 1000)
• Electrician arrives: 2-4 hours
• ✅ Do: Inform customers
• ❌ Don't: Operate without power"""
                ]
            },
            
            'electrician_scenarios': {
                'patterns': [r'electrician scenario|electrician situation|electrician case|electrician lai kasto hunxa'],
                'responses': [
                    """📋 **Electrician Scenarios & Solutions**

🔧 **Daily Work Scenarios:**

**1. Morning Routine**
✅ Check app for new requests
✅ Accept nearby jobs
✅ Plan route for the day
✅ Update status to 'Enroute'

**2. On-Site Work**
✅ Arrive at customer location
✅ Diagnose the problem
✅ Provide estimate to customer
✅ Update status to 'Working'
✅ Complete the job

**3. Adding Extra Charges**
✅ Customer requests additional work
✅ Update extra charges in app
✅ Get customer confirmation
✅ Complete and update final total

**4. Job Completion**
✅ Update status to 'Completed'
✅ Get payment from customer
✅ Request rating from customer
✅ Move to next job

**5. End of Day**
✅ Track total earnings
✅ Review completed jobs
✅ Update availability
✅ Prepare for next day

💡 **Pro Tips:**
• Always update your location
• Respond to requests quickly
• Keep customers informed
• Maintain good ratings"""
                ]
            },
            
            # ========== CUSTOMER PROBLEM-BASED RESPONSES ==========
            
            'no_power': {
                'patterns': [r'no power|power cut|electricity gone|no electricity|power outage|light gone'],
                'responses': [
                    """⚡ **No Power? Here's What to Do**

**Quick Checks:**
1️⃣ Check if main MCB is ON
2️⃣ Check if neighbors have power
3️⃣ Check load shedding schedule

**If MCB is OFF:**
• Turn it back ON
• If it trips again → Short circuit or overload
• Unplug some devices and try again

**If still no power:**
• Book an **Emergency** electrician
• Arrives in 2-4 hours
• Fixed price: Rs 1000

📌 **Safety:** Never touch wires with wet hands!"""
                ]
            },
            
            'flickering_lights': {
                'patterns': [r'flicker|flickering|lights flicker|blinking|light flickering'],
                'responses': [
                    """💡 **Lights Flickering? Solutions**

**Possible Causes:**
1️⃣ Loose bulb connection
2️⃣ Loose switch connection
3️⃣ Low voltage in your area
4️⃣ Old/damaged wiring

**What to Do:**
✅ Try a different bulb
✅ Tighten the bulb
✅ Check if other lights flicker

**If problem persists:**
• Book a **Normal** service
• Electrician arrives in 3-5 days
• Fixed price: Rs 300

⚠️ **Warning:** Don't ignore flickering lights - it could be a wiring issue!"""
                ]
            },
            
            'socket_not_working': {
                'patterns': [r'socket not working|plug not working|socket dead|outlet not working'],
                'responses': [
                    """🔌 **Socket Not Working? Solutions**

**Quick Checks:**
1️⃣ Try a different device in the socket
2️⃣ Check if MCB for that room is ON
3️⃣ Try another socket nearby

**If socket is dead:**
• Could be loose wiring
• Socket might be damaged
• MCB might have tripped

**What to Do:**
• Book a **Normal** service
• Electrician arrives in 3-5 days
• Fixed price: Rs 300

💡 **Safety:** Don't try to fix it yourself!"""
                ]
            },
            
            'mcb_tripping': {
                'patterns': [r'mcb tripping|breaker trips|circuit breaker|mcb trip|fuse trip'],
                'responses': [
                    """⚡ **MCB Tripping? Solutions**

**Why MCB trips:**
1️⃣ Short circuit (live + neutral touch)
2️⃣ Overload (too many devices)
3️⃣ Earth fault (current leaking)

**What to Do:**
✅ Unplug all devices from that line
✅ Try turning MCB back ON
✅ If it trips again → Call electrician

**Don't:**
❌ Force MCB ON repeatedly
❌ Use thin wire (jumper)
❌ Ignore the problem

**Book Now:**
• Normal service: Rs 300 (3-5 days)
• Emergency service: Rs 1000 (2-4 hours)"""
                ]
            },
            
            'inverter_not_working': {
                'patterns': [r'inverter not working|inverter problem|battery issue|ups problem|backup not working'],
                'responses': [
                    """🔋 **Inverter Not Working? Solutions**

**Quick Checks:**
1️⃣ Check if inverter is ON
2️⃣ Check battery water level
3️⃣ Check battery terminals
4️⃣ Check if MCB for inverter is ON

**Common Issues:**
• Battery is dead (3-5 years old)
• Low water in battery
• Loose terminal connections

**What to Do:**
• Book a **Normal** service
• Electrician arrives in 3-5 days
• Fixed price: Rs 300

💡 **Tip:** Battery maintenance is important!"""
                ]
            },
            
            'ac_not_cooling': {
                'patterns': [r'ac not cooling|ac problem|air conditioner issue|ac not working|cooling problem'],
                'responses': [
                    """❄️ **AC Not Cooling? Solutions**

**Quick Checks:**
1️⃣ Check if AC is in COOL mode
2️⃣ Check temperature setting
3️⃣ Clean the air filter
4️⃣ Check remote control batteries

**Common Issues:**
• Dirty air filter
• Low gas (refrigerant)
• Faulty compressor
• Dirty condenser coils

**What to Do:**
• Book a **Normal** service
• Electrician arrives in 3-5 days
• Fixed price: Rs 300

💡 **Tip:** Clean filters monthly for better cooling!"""
                ]
            },
            
            'burning_smell': {
                'patterns': [r'burning smell|smoke from wires|wire burning|electrical burning|burning odor'],
                'responses': [
                    """🔥 **Burning Smell from Wires? URGENT!**

**This is an EMERGENCY situation!**

**What to Do IMMEDIATELY:**
1️⃣ Turn OFF the main MCB
2️⃣ Don't use any electrical device
3️⃣ Keep fire extinguisher ready
4️⃣ Book **Emergency** electrician

**Don't:**
❌ Touch wires with bare hands
❌ Pour water on electrical fire
❌ Turn MCB back ON

**Emergency Service:**
• Arrives in 2-4 hours
• Available 24/7
• Fixed price: Rs 1000

📞 **Emergency:** Call 101 for fire brigade if needed!"""
                ]
            },
            
            'electric_shock': {
                'patterns': [r'shock|electric shock|got shock|shocked|touched wire'],
                'responses': [
                    """⚡ **ELECTRIC SHOCK - EMERGENCY!**

**Immediate Actions:**
1️⃣ Turn OFF main MCB
2️⃣ **DO NOT** touch person with bare hands
3️⃣ Use DRY wooden stick to separate
4️⃣ Call ambulance: 102 or 103

**After victim is safe:**
• Check for burns
• Keep them lying down
• Don't give water if unconscious

**Prevention:**
✅ Always use 3-pin plugs
✅ Check wires regularly
✅ Install RCCB in home

📞 **Emergency Contact:**
• Ambulance: 102, 103
• Fire Brigade: 101
• Book Emergency Electrician: Rs 1000 (2-4 hours)"""
                ]
            },
            
            # ========== ELECTRICIAN PROBLEM-BASED RESPONSES ==========
            
            'no_jobs_available': {
                'patterns': [r'no jobs available|no work|no requests|no jobs|work nhi vako|work nai chaina'],
                'responses': [
                    """🔍 **No Jobs Available? Here's What to Do**

**Possible Reasons:**
1️⃣ Your location is not updated
2️⃣ Not many requests in your area
3️⃣ Your rating might be low
4️⃣ You're marked as unavailable

**Solutions:**
✅ Update your location regularly
✅ Check 'Live Feed' frequently
✅ Maintain good rating (4.5+)
✅ Toggle availability to 'Available'
✅ Accept jobs quickly when they appear

💡 **Pro Tip:** Keep your profile updated and respond quickly to requests!"""
                ]
            },
            
            'customer_not_responding': {
                'patterns': [r'customer not responding|customer not answering|customer no reply|customer phone off'],
                'responses': [
                    """📵 **Customer Not Responding?**

**What to do:**
1️⃣ Call the customer directly (phone number provided)
2️⃣ Send a message through the app
3️⃣ Wait for 15 minutes
4️⃣ If still no response, mark as 'Enroute' and go to location
5️⃣ Contact support if issue persists

**Important:**
• Always try to reach customer before going
• If customer confirms, proceed with job
• If no response after 30 mins, contact support

📞 Support: 01-4XXXXXX"""
                ]
            },
            
            'customer_refuses_pay': {
                'patterns': [r'customer refuses to pay|customer not paying|customer won\'t pay|payment issue|pay garxaina'],
                'responses': [
                    """💰 **Customer Refuses to Pay?**

**What to do:**
1️⃣ Politely explain the charges (base + extra)
2️⃣ Show them the price breakdown in app
3️⃣ If they still refuse, contact support immediately
4️⃣ Don't argue with customer
5️⃣ Report issue in app

**Prevention:**
✅ Discuss charges BEFORE starting work
✅ Get customer approval for extra charges
✅ Keep payment receipt ready
✅ Take photos of work done (if needed)

📞 Support: 01-4XXXXXX"""
                ]
            },
            
            'customer_complaint': {
                'patterns': [r'customer complaint|customer unhappy|customer unsatisfied|customer complain|gali khako'],
                'responses': [
                    """😤 **Customer Complaint? How to Handle**

**How to handle:**
1️⃣ Listen to their concern calmly
2️⃣ Apologize if you made a mistake
3️⃣ Try to resolve the issue professionally
4️⃣ If needed, offer to fix the problem
5️⃣ If you can't resolve, contact support

**Prevention:**
✅ Communicate clearly before starting
✅ Explain all charges upfront
✅ Keep customer updated on progress
✅ Do quality work

💡 **Remember:** Good service = Good ratings = More jobs!"""
                ]
            },
            
            'electrician_low_rating': {
                'patterns': [r'low rating|bad rating|poor rating|rating low|less rating|rating khattam'],
                'responses': [
                    """⭐ **Low Rating? How to Improve**

**Why you might have low rating:**
1️⃣ Late arrival
2️⃣ Poor communication
3️⃣ Quality issues
4️⃣ Price disputes

**How to improve:**
✅ Arrive on time (or early)
✅ Communicate clearly with customers
✅ Do quality work
✅ Be polite and professional
✅ Explain charges upfront
✅ Ask for rating after job completion

💡 **Goal:** Maintain 4.5+ rating for more jobs!"""
                ]
            },
            
            'payment_delayed': {
                'patterns': [r'payment delayed|payment not received|payment pending|bill not paid|payment aayena'],
                'responses': [
                    """💸 **Payment Delayed?**

**For Cash Payments:**
• Get payment immediately after job completion
• Don't leave without payment

**For Online Payments:**
• Check your earnings dashboard
• Payments are processed within 24-48 hours
• Contact support if delayed beyond 48 hours

**What to do:**
1️⃣ Check your earnings dashboard
2️⃣ Verify payment status
3️⃣ Contact support if issue persists

📞 Support: 01-4XXXXXX"""
                ]
            },
            
            'no_nearby_jobs': {
                'patterns': [r'no nearby jobs|no jobs near me|no jobs in my area|najik ma chaina'],
                'responses': [
                    """📍 **No Nearby Jobs?**

**Why this happens:**
1️⃣ Your location is not updated
2️⃣ Not many requests in your area
3️⃣ Other electricians are accepting faster

**Solutions:**
✅ Update your location regularly
✅ Check 'Live Feed' more frequently
✅ Be available and toggle ON
✅ Maintain good rating

**Pro Tip:** Update location multiple times a day to get more nearby requests!"""
                ]
            },
            
            'job_takes_long': {
                'patterns': [r'job takes long|job time too much|work taking too long|job duration|time lagyo'],
                'responses': [
                    """⏰ **Job Taking Too Long?**

**How to manage time better:**
1️⃣ Plan your route before starting
2️⃣ Check tools before going to site
3️⃣ Diagnose problem quickly
4️⃣ Keep customer updated

**If job is taking longer:**
• Communicate with customer
• Explain why it's taking time
• Don't rush - quality matters
• If needed, schedule follow-up

💡 **Remember:** Quality work is better than quick work!"""
                ]
            },
            
            # ========== EXISTING INTENTS ==========
            
            'app_overview': {
                'patterns': [r'about app|app ko barema|what is this app|electrician manager|app ke ho|platform ko barema'],
                'responses': [
                    """⚡ **Electrician Manager - App Overview**

**What is this app?**
This is Nepal's first on-demand electrician service booking platform. We connect customers with verified electricians in their area.

**Key Features:**
✅ Book electricians in minutes
✅ Fixed pricing - No hidden charges
✅ Real-time tracking
✅ Verified & licensed electricians
✅ 24/7 emergency service
✅ Rating & review system

**For Customers:** Get reliable electricians at your doorstep
**For Electricians:** Get more work and grow your business

**Available on:** Web, Mobile (Coming soon)"""
                ]
            },
            
            'price': {
                'patterns': [r'price|cost|rate|charge|how much|how much cost|service price|what is the price|pricing'],
                'responses': [
                    "💰 **Our Pricing Structure:**\n\n• 🟢 **Normal (3-5 days)**: Rs 300\n• 🟡 **Urgent (24-48 hours)**: Rs 600\n• 🔴 **Emergency (2-4 hours)**: Rs 1000\n\n📌 These are **FIXED prices** - No travel charge or extra fees!\n📌 Only extra parts/labour may be added if needed."
                ]
            },
            
            'emergency_service': {
                'patterns': [r'emergency service|emergency|emergency price|emergency cost'],
                'responses': [
                    "🔴 **Emergency Service (2-4 hours):**\n\n• Electrician arrives within 2-4 hours\n• Available 24/7, including nights & holidays\n• Priority dispatch\n• **Fixed price: Rs 1000**\n\n👉 **To request:**\n1. Go to 'New Request'\n2. Select 'Emergency' priority\n3. Mark your location\n4. Submit!"
                ]
            },
            
            'urgent_service': {
                'patterns': [r'urgent service|urgent|urgent price|urgent cost'],
                'responses': [
                    "🟡 **Urgent Service (24-48 hours):**\n\n• Completed within 24-48 hours\n• For moderate priority issues\n• Faster than normal service\n• **Fixed price: Rs 600**"
                ]
            },
            
            'normal_service': {
                'patterns': [r'normal service|normal|normal price|normal cost'],
                'responses': [
                    "🟢 **Normal Service (3-5 days):**\n\n• Completed within 3-5 days\n• Best for non-urgent issues\n• You can choose your available time slot\n• **Fixed price: Rs 300**\n\nSchedule at your convenience!"
                ]
            },
            
            'track': {
                'patterns': [r'track|status|where|update|request status|track request|my request'],
                'responses': [
                    "📍 **How to Track Your Request:**\n\n**Steps:**\n1. Login to your account\n2. Go to 'My Requests'\n3. Click on your request\n4. See real-time status\n\n**Status meanings:**\n• Pending → Waiting for electrician\n• Assigned → Electrician appointed\n• Enroute → On their way\n• Working → At your location\n• Completed → Job finished"
                ]
            },
            
            'cancel': {
                'patterns': [r'cancel|cancel request|delete request|remove request|stop request'],
                'responses': [
                    "❌ **How to Cancel a Request:**\n\n**Conditions:**\n• Can only cancel if status is 'Pending'\n• Cannot cancel after electrician is assigned\n\n**Steps:**\n1. Go to 'My Requests'\n2. Find your request\n3. Click 'Cancel' button\n4. Confirm cancellation\n\n✅ Request will be cancelled immediately!"
                ]
            },
            
            'payment': {
                'patterns': [r'pay|payment|esewa|khalti|cash|how to pay|pay online|payment method'],
                'responses': [
                    "💳 **Payment Methods:**\n\n• 💵 **Cash** - Pay after job completion\n• 🏦 **eSewa** - Online payment\n• 💰 **Khalti** - Online payment\n• 🏧 **ConnectIPS** - Bank transfer\n\n**Process:**\n1. Job completed\n2. Receive invoice\n3. Make payment\n4. Rate the electrician\n\n✅ Pay only AFTER the work is done!"
                ]
            },
            
            'rating': {
                'patterns': [r'rate|rating|review|feedback|give rating|rate electrician'],
                'responses': [
                    "⭐ **How to Rate Your Electrician:**\n\n**After job completion:**\n1. Go to 'My Requests'\n2. Find 'Completed' request\n3. Click 'Rate' button\n4. Choose 1-5 stars\n5. Write a review\n\nYour feedback helps us improve!\nGood ratings = More jobs for electricians!"
                ]
            },
            
            'contact': {
                'patterns': [r'contact|support|help|customer care|call|phone|email|complaint'],
                'responses': [
                    "📞 **Contact Information:**\n\n• 📧 **Email:** support@electricianmanager.com\n• 📱 **Phone:** 01-4XXXXXX\n• 💬 **WhatsApp:** 98XXXXXXXX\n• 🏢 **Office:** Kathmandu, Nepal\n\n⏰ **Support Hours:** 24/7\n\nFor emergencies, use 'Emergency' priority in app!"
                ]
            },
            
            'default': {
                'patterns': [],
                'responses': [
                    "🤔 I didn't quite understand. Please rephrase.\n\n**I can help with:**\n💰 Price info (Rs 300, Rs 600, Rs 1000)\n🔴 Emergency service\n📍 Track request\n💳 Payment methods\n⭐ Rating guide\n📞 Contact support\n❌ Cancel request\n🔧 Join as electrician\n⚡ Electricity questions\n💡 Appliance issues\n\nWhat would you like to know?"
                ]
            }
        }
    
    def get_response(self, user_message, user=None):
        """Get bot response based on intent matching"""
        user_message = user_message.lower().strip()
        
        # Check for electrician-specific queries first
        if user and hasattr(user, 'role') and user.role == 'electrician':
            electrician_response = self._get_electrician_response(user_message, user)
            if electrician_response:
                return electrician_response
        
        # Check intents
        for intent, data in self.intents.items():
            if intent == 'default':
                continue
            for pattern in data['patterns']:
                if re.search(pattern, user_message, re.IGNORECASE):
                    return random.choice(data['responses'])
        
        # Default response
        return random.choice(self.intents['default']['responses'])
    
    def _get_electrician_response(self, message, user):
        """Handle electrician-specific queries"""
        message_lower = message.lower()
        
        # Jobs related queries
        if any(word in message_lower for word in ['job', 'jobs', 'request', 'requests', 'work', 'task', 'my job']):
            try:
                from jobs.models import ServiceRequest
                active = ServiceRequest.objects.filter(
                    electrician=user
                ).exclude(status__in=['completed', 'cancelled']).count()
                
                completed = ServiceRequest.objects.filter(
                    electrician=user,
                    status='completed'
                ).count()
                
                pending = ServiceRequest.objects.filter(status='pending').count()
                
                return f"""📋 **Your Jobs Summary**

• 🟡 Active Jobs: {active}
• ✅ Completed Jobs: {completed}
• 🔔 Available Jobs: {pending}

💡 Check 'Live Feed' to accept new jobs within 10km!"""
            except:
                pass
        
        # Earnings related queries
        elif any(word in message_lower for word in ['earnings', 'income', 'money', 'salary', 'payment', 'paid', 'earning']):
            try:
                profile = user.electrician_profile
                total_earnings = profile.total_earnings if profile else 0
                total_jobs = profile.total_jobs if profile else 0
                
                return f"""💰 **Your Earnings**
                
• Total Earnings: Rs {total_earnings:,.2f}
• Total Jobs: {total_jobs}
• Average per Job: Rs {total_earnings/total_jobs if total_jobs > 0 else 0:,.2f}

📈 Check 'Earnings' page for detailed reports!"""
            except:
                pass
        
        # Rating related queries
        elif any(word in message_lower for word in ['rating', 'ratings', 'review', 'reviews', 'feedback', 'star']):
            try:
                from jobs.models import Rating
                profile = user.electrician_profile
                rating = profile.rating if profile else 0
                total_ratings = Rating.objects.filter(electrician=user).count()
                
                return f"""⭐ **Your Rating**
                
• Current Rating: {rating}/5.0
• Total Reviews: {total_ratings}

💡 Keep providing quality service to improve your rating!"""
            except:
                pass
        
        # Availability related queries
        elif any(word in message_lower for word in ['available', 'availability', 'busy', 'status']):
            try:
                profile = user.electrician_profile
                status = "✅ Available" if profile and profile.is_available else "❌ Unavailable"
                
                return f"""🔄 **Your Availability Status**
                
• Status: {status}

💡 Click 'Toggle Availability' button to change your status."""
            except:
                pass
        
        # Profile related queries
        elif any(word in message_lower for word in ['profile', 'account', 'info', 'information', 'my profile']):
            try:
                profile = user.electrician_profile
                return f"""👤 **Your Profile**
                
• Name: {user.get_full_name() or user.username}
• Email: {user.email}
• Phone: {user.phone or 'Not set'}
• License: {profile.license_number if profile and profile.license_number else 'Not set'}
• Experience: {profile.experience_years if profile else 0} years
• Rating: {profile.rating if profile else 0}/5.0

📝 Update your profile from 'My Profile' page!"""
            except:
                pass
        
        # Location related queries
        elif any(word in message_lower for word in ['location', 'locate', 'where', 'address', 'my location']):
            try:
                profile = user.electrician_profile
                lat = profile.current_lat if profile else None
                lng = profile.current_lng if profile else None
                
                if lat and lng:
                    return f"""📍 **Your Current Location**
                    
• Latitude: {lat}
• Longitude: {lng}

💡 Update your location regularly to get nearby jobs!"""
                else:
                    return """📍 **Location Not Set**

💡 Please update your location from the dashboard to receive nearby job requests."""
            except:
                pass
        
        # Statistics
        elif any(word in message_lower for word in ['statistics', 'stats', 'my stats']):
            try:
                profile = user.electrician_profile
                from jobs.models import ServiceRequest, Rating
                completed = ServiceRequest.objects.filter(electrician=user, status='completed').count()
                active = ServiceRequest.objects.filter(electrician=user).exclude(status__in=['completed', 'cancelled']).count()
                ratings = Rating.objects.filter(electrician=user).count()
                
                return f"""📊 **Your Statistics**

• 📋 Completed Jobs: {completed}
• 🟡 Active Jobs: {active}
• ⭐ Total Ratings: {ratings}
• 💰 Total Earnings: Rs {profile.total_earnings if profile else 0:,.2f}
• 📈 Average Rating: {profile.rating if profile else 0}/5.0

💡 Keep up the great work!"""
            except:
                pass
        
        # How to accept jobs
        elif 'accept jobs' in message_lower or 'how to accept' in message_lower:
            return """🔧 **How to Accept Jobs**

1️⃣ Go to 'Live Feed' from dashboard
2️⃣ See all available requests within 10km
3️⃣ Check job details: problem, priority, distance
4️⃣ Click 'Accept' button
5️⃣ Job will be assigned to you

💡 **Tips:**
• Accept only jobs you can complete
• Check distance before accepting
• Respond quickly for better chances

✅ Once accepted, update status to 'Enroute' and start your journey!"""
        
        # How to add charges
        elif 'add charges' in message_lower or 'extra charges' in message_lower:
            return """💰 **How to Add Extra Charges**

1️⃣ Go to 'Active Jobs'
2️⃣ Find the job you're working on
3️⃣ Click 'Add Extra Charges' button
4️⃣ Enter parts charge
5️⃣ Enter labour charge
6️⃣ Add description (optional)
7️⃣ Click 'Save'

📌 **Important:**
• Only add charges when 'Working'
• Customer must approve charges
• Final total updates automatically

💡 Be transparent with customers about extra charges!"""
        
        # Help
        elif any(word in message_lower for word in ['help', 'guide', 'how to', 'support']):
            return """🆘 **Quick Guide for Electricians**

1️⃣ **Accept Jobs**: Go to 'Live Feed' → Find jobs within 10km → Click 'Accept'
2️⃣ **Update Status**: Go to 'Active Jobs' → Select job → Update status (Enroute/Working/Completed)
3️⃣ **Add Charges**: When 'Working' → Click 'Add Extra Charges' → Add parts/labour
4️⃣ **View Earnings**: Go to 'Earnings' → View charts and reports
5️⃣ **Update Location**: Click 'Update Location' → Set your current position

❓ Need more help? Ask me anything!"""
        
        # Greeting
        elif any(word in message_lower for word in ['hello', 'hi', 'hey', 'greetings']):
            return f"""👋 Hello {user.username}!

I'm your electrician assistant. I can help you with:
• 📋 Job management
• 💰 Earnings tracking
• ⭐ Rating information
• 📍 Location updates
• 🆘 Any work-related questions

What would you like to know today?"""
        
        return None
    
    def get_quick_replies(self, user=None):
        """Quick reply buttons based on user role"""
        if user and hasattr(user, 'role') and user.role == 'electrician':
            return [
                "📋 My Jobs",
                "💰 My Earnings",
                "⭐ My Rating",
                "🔍 Available Jobs",
                "👤 My Profile",
                "📍 My Location",
                "🔄 Availability",
                "📊 My Stats",
                "🆘 Guide"
            ]
        else:
            return [
                "⚡ No power in house",
                "💡 Lights flickering",
                "🔌 Socket not working",
                "⚡ MCB tripping",
                "🔋 Inverter not working",
                "❄️ AC not cooling",
                "🔥 Burning smell",
                "⚡ Electric shock",
                "💰 Price",
                "📝 How to request service?",
                "📍 Track Request",
                "❌ Cancel Request",
                "⭐ Rate Electrician",
                "📞 Support"
            ]
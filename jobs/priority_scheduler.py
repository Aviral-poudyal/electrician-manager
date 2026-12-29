from django.utils import timezone
from datetime import timedelta

class PriorityScheduler:
    
    PRIORITY_ORDER = {
        'emergency': 1,
        'urgent': 2,
        'normal': 3,
    }
    
    PRIORITY_FEE = {
        'normal': 0,
        'urgent': 100,
        'emergency': 200,
    }
    
    SLA_HOURS = {
        'normal': 72,
        'urgent': 48,
        'emergency': 4,
    }
    
    @classmethod
    def calculate_price(cls, priority, distance_km):
        if priority == 'normal':
            base = 500
        elif priority == 'urgent':
            base = 800
        else:
            base = 1200
        
        travel_charge = distance_km * 10
        priority_fee = cls.PRIORITY_FEE.get(priority, 0)
        
        return {
            'base_price': base,
            'travel_charge': travel_charge,
            'priority_fee': priority_fee,
            'total': base + travel_charge + priority_fee
        }
    
    @classmethod
    def get_eta_message(cls, priority):
        messages = {
            'emergency': "🔴 Will arrive within 2-4 hours",
            'urgent': "🟡 Will arrive within 24-48 hours",
            'normal': "🟢 Will contact within 3-5 days"
        }
        return messages.get(priority, messages['normal'])
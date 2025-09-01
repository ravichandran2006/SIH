# src/tools/sms_notification_tool.py
import os
from twilio.rest import Client
from src.core.base_tool import BaseTool
from typing import Dict, Any

class SMSNotificationTool(BaseTool):
    def __init__(self):
        super().__init__("SMSNotificationTool")
        self.required_params = ["phone_number", "message", "priority"]
        self.optional_params = ["language", "farmer_name", "scheduled_time"]
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.twilio_phone = os.getenv("TWILIO_PHONE_NUMBER")
        
    async def _fetch_real_data(self, phone_number: str, message: str, priority: str, **kwargs) -> Dict[str, Any]:
        """
        Integrate with SMS gateway provider (Twilio, AWS SNS, etc.)
        """
        if not all([self.account_sid, self.auth_token, self.twilio_phone]):
            raise Exception("Twilio credentials not configured. Set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER")
        
        language = kwargs.get("language", "english")
        farmer_name = kwargs.get("farmer_name", "Farmer")
        
        try:
            # Primary: Twilio SMS API
            client = Client(self.account_sid, self.auth_token)
            
            # Format message with farmer name and context
            formatted_message = self._format_message(message, farmer_name, priority, language)
            
            # Ensure phone number is properly formatted
            formatted_phone = self._format_phone_number(phone_number)
            
            # Send SMS
            message_obj = client.messages.create(
                body=formatted_message,
                from_=self.twilio_phone,
                to=formatted_phone,
                status_callback=f"{os.getenv('API_BASE_URL', '')}/api/sms/status",  # Optional webhook
                max_price="0.50",  # Set price limit
                validity_period=86400  # 24 hours validity
            )
            
            return {
                "message_sid": message_obj.sid,
                "status": message_obj.status,
                "to": message_obj.to,
                "from": message_obj.from_,
                "body": message_obj.body,
                "date_created": message_obj.date_created.isoformat() if message_obj.date_created else None,
                "price": message_obj.price,
                "price_unit": message_obj.price_unit,
                "direction": message_obj.direction,
                "error_code": message_obj.error_code,
                "error_message": message_obj.error_message,
                "delivery_info": {
                    "segments": message_obj.num_segments,
                    "media_count": message_obj.num_media,
                    "account_sid": message_obj.account_sid
                },
                "metadata": {
                    "priority": priority,
                    "language": language,
                    "farmer_name": farmer_name,
                    "message_type": "agricultural_advisory"
                },
                "data_source": "twilio_sms"
            }
            
        except Exception as e:
            # Secondary: AWS SNS
            try:
                import boto3
                
                sns = boto3.client(
                    'sns',
                    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
                    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
                    region_name=os.getenv('AWS_REGION', 'us-east-1')
                )
                
                formatted_message = self._format_message(message, farmer_name, priority, language)
                formatted_phone = self._format_phone_number(phone_number)
                
                response = sns.publish(
                    PhoneNumber=formatted_phone,
                    Message=formatted_message,
                    MessageAttributes={
                        'AWS.SNS.SMS.SenderID': {
                            'DataType': 'String',
                            'StringValue': 'FarmAI'
                        },
                        'AWS.SNS.SMS.SMSType': {
                            'DataType': 'String',
                            'StringValue': 'Transactional'  # For important notifications
                        }
                    }
                )
                
                return {
                    "message_id": response.get('MessageId'),
                    "status": "queued",
                    "to": formatted_phone,
                    "body": formatted_message,
                    "data_source": "aws_sns"
                }
                
            except Exception as e2:
                # Tertiary: Local SMS gateway or alternative service
                try:
                    # This would integrate with local SMS gateway providers
                    local_sms_url = os.getenv("LOCAL_SMS_GATEWAY_URL")
                    local_api_key = os.getenv("LOCAL_SMS_API_KEY")
                    
                    if local_sms_url and local_api_key:
                        response = await self._make_api_request(
                            url=local_sms_url,
                            method="POST",
                            headers={"Authorization": f"Bearer {local_api_key}"},
                            json_data={
                                "to": phone_number,
                                "message": message,
                                "sender_id": "FarmAI"
                            }
                        )
                        
                        return {
                            "message_id": response.get("message_id"),
                            "status": response.get("status", "sent"),
                            "data_source": "local_sms_gateway"
                        }
                        
                except Exception as e3:
                    raise Exception(f"All SMS services failed. Twilio: {str(e)}, AWS: {str(e2)}, Local: {str(e3)}")
    
    def _format_message(self, message: str, farmer_name: str, priority: str, language: str) -> str:
        """Format SMS message with proper greeting and context"""
        
        # Greeting based on language
        greetings = {
            "english": f"Dear {farmer_name}",
            "hindi": f"प्रिय {farmer_name} जी",
            "tamil": f"அன்புள்ள {farmer_name}",
            "telugu": f"ప్రియ {farmer_name}",
            "kannada": f"ಪ್ರಿಯ {farmer_name}",
            "marathi": f"प्रिय {farmer_name}",
            "gujarati": f"પ્રિય {farmer_name}",
            "punjabi": f"ਪਿਆਰੇ {farmer_name}"
        }
        
        # Priority indicators
        priority_indicators = {
            "URGENT": "🚨 URGENT",
            "HIGH": "⚠️ Important",
            "MEDIUM": "ℹ️ Advisory",
            "INFO": "💡 Info"
        }
        
        # Signature based on language
        signatures = {
            "english": "\n- FarmAI Advisor\nReply STOP to unsubscribe",
            "hindi": "\n- FarmAI सलाहकार\nबंद करने के लिए STOP भेजें",
            "tamil": "\n- FarmAI ஆலோசகர்\nநிறுத்த STOP என்று அனுப்பவும்",
            "telugu": "\n- FarmAI సలహాదారు\nఆపడానికి STOP పంపండి",
            "kannada": "\n- FarmAI ಸಲಹೆಗಾರ\nನಿಲ್ಲಿಸಲು STOP ಕಳುಹಿಸಿ",
            "marathi": "\n- FarmAI सल्लागार\nथांबवण्यासाठी STOP पाठवा",
            "gujarati": "\n- FarmAI સલાહકાર\nબંધ કરવા માટે STOP મોકલો",
            "punjabi": "\n- FarmAI ਸਲਾਹਕਾਰ\nਬੰਦ ਕਰਨ ਲਈ STOP ਭੇਜੋ"
        }
        
        greeting = greetings.get(language, greetings["english"])
        priority_text = priority_indicators.get(priority, "")
        signature = signatures.get(language, signatures["english"])
        
        # Construct final message
        formatted_message = f"{priority_text}\n{greeting},\n\n{message}{signature}"
        
        # Ensure message is within SMS length limit (160 characters for single SMS)
        if len(formatted_message) > 1600:  # Allow up to 10 SMS segments
            # Truncate message and add indicator
            truncate_indicator = "...[More details in app]"
            max_length = 1600 - len(truncate_indicator)
            formatted_message = formatted_message[:max_length] + truncate_indicator
        
        return formatted_message
    
    def _format_phone_number(self, phone_number: str) -> str:
        """Format phone number for international SMS"""
        
        # Remove all non-digit characters
        clean_number = ''.join(filter(str.isdigit, phone_number))
        
        # Add country code if missing
        if len(clean_number) == 10:  # Indian mobile number
            clean_number = "+91" + clean_number
        elif len(clean_number) == 11 and clean_number.startswith("91"):
            clean_number = "+" + clean_number
        elif not clean_number.startswith("+"):
            clean_number = "+" + clean_number
        
        return clean_number
    
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["message_sid", "status"] if "message_sid" in data else ["message_id", "status"]
        return all(field in data for field in required_fields) and \
               data.get("status") in ["queued", "sent", "delivered", "failed"]

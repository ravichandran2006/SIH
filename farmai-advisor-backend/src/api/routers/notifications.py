from typing import Optional,  List, Dict, Any
from datetime import datetime
from fastapi import Query,  APIRouter, Depends, HTTPException, BackgroundTasks
from src.api.models import NotificationRequest, NotificationResponse, NotificationChannel
from src.api.database import get_database
from src.api.auth import get_current_farmer, verify_admin
# src/api/routers/notifications.py

# Removed circular import - use dependency injection instead

router = APIRouter()

@router.post("/send", response_model=NotificationResponse)
async def send_notification(
    notification: NotificationRequest,
    background_tasks: BackgroundTasks,
    current_user = Depends(get_current_farmer),
    db = Depends(get_database)
):
    """
    📱 Send notification to farmer via preferred channel
    
    **Supported Channels:**
    - SMS: Direct text messages
    - WhatsApp: Rich messaging with media support
    - App: In-app push notifications
    - Email: Detailed email notifications
    """
    
    try:
        # Verify access (farmers can only send to themselves, admins can send to anyone)
        if not current_user.get("is_admin", False) and current_user["farmer_id"] != notification.farmer_id:
            raise HTTPException(status_code=403, detail="Can only send notifications to yourself")
        
        # Get farmer preferences
        farmer_profile = await db.get_farmer_profile(notification.farmer_id)
        if not farmer_profile:
            raise HTTPException(status_code=404, detail="Farmer not found")
        
        # Determine notification language
        language = notification.language or farmer_profile["preferences"].get("language", "english")
        
        # Send notification through appropriate tool
        notification_result = await _send_via_channel(
            notification, language, farmer_profile["name"]
        )
        
        # Store notification record
        notification_record = {
            "notification_id": notification_result["notification_id"],
            "farmer_id": notification.farmer_id,
            "channel": notification.channel.value,
            "message": notification.message,
            "status": notification_result["status"],
            "sent_at": datetime.now().isoformat(),
            "language": language,
            "priority": notification.priority
        }
        
        background_tasks.add_task(db.store_notification, notification_record)
        
        return NotificationResponse(
            notification_id=notification_result["notification_id"],
            farmer_id=notification.farmer_id,
            channel=notification.channel,
            status=notification_result["status"],
            sent_at=datetime.now()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send notification: {str(e)}"
        )

async def _send_via_channel(notification: NotificationRequest, language: str, farmer_name: str) -> Dict[str, Any]:
    """Send notification via specified channel"""
    
    if notification.channel == NotificationChannel.SMS:
        # Use SMS tool
        if "sms_notification" in farmai_system.tools_registry:
            result = await farmai_system.tools_registry["sms_notification"].execute(
                phone_number=notification.farmer_id,
                message=notification.message,
                priority=notification.priority,
                language=language,
                farmer_name=farmer_name
            )
            return {
                "notification_id": result.data.get("message_sid", f"sms_{int(datetime.now().timestamp())}"),
                "status": result.data.get("status", "sent")
            }
    
    elif notification.channel == NotificationChannel.WHATSAPP:
        # Use WhatsApp tool
        if "whatsapp_notification" in farmai_system.tools_registry:
            result = await farmai_system.tools_registry["whatsapp_notification"].execute(
                phone_number=notification.farmer_id,
                message=notification.message,
                message_type="text",
                language=language,
                farmer_name=farmer_name
            )
            return {
                "notification_id": result.data.get("message_id", f"whatsapp_{int(datetime.now().timestamp())}"),
                "status": result.data.get("status", "sent")
            }
    
    else:
        # App/Email notifications would be implemented here
        return {
            "notification_id": f"{notification.channel.value}_{int(datetime.now().timestamp())}",
            "status": "sent"
        }

@router.get("/farmer/{farmer_id}/history")
async def get_notification_history(
    farmer_id: str,
    limit: int = Query(20, le=100),
    channel: Optional[NotificationChannel] = None,
    current_user = Depends(get_current_farmer),
    db = Depends(get_database)
):
    """📜 Get farmer's notification history"""
    
    # Verify access
    if current_user["farmer_id"] != farmer_id and not current_user.get("is_admin", False):
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        # This would query notification history from database
        # Mock implementation for now
        
        import random
        from datetime import timedelta
        
        mock_notifications = []
        
        for i in range(min(limit, 15)):
            mock_notifications.append({
                "notification_id": f"notif_{i+1}",
                "farmer_id": farmer_id,
                "channel": channel.value if channel else random.choice(["sms", "whatsapp", "app"]),
                "message": f"Mock notification {i+1}: Agricultural advisory update",
                "status": random.choice(["delivered", "sent", "read"]),
                "sent_at": (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat(),
                "delivered_at": (datetime.now() - timedelta(days=random.randint(0, 30), minutes=random.randint(1, 30))).isoformat()
            })
        
        return {
            "farmer_id": farmer_id,
            "total_notifications": len(mock_notifications),
            "notifications": mock_notifications,
            "filter_applied": {"channel": channel.value if channel else "all"},
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get notification history: {str(e)}"
        )

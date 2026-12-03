from .models import Notification,CustomUser,Job

def notification(request):
    notification_count=0
    if request.user.is_authenticated:
        notification_count=Notification.objects.filter(user_id=request.user.id,is_read=0).count()
    return {'notification_count':notification_count}

def user_pending(request):
    u_pending=0
    if request.user.is_authenticated:
        u_pending=CustomUser.objects.filter(status=0,is_superuser=0).count()
    return {'user_pending':u_pending}

def job_pending(request):
    j_pending=0
    if request.user.is_authenticated:
        j_pending=Job.objects.filter(admin_approval='pending',employer__user__status=1).count()
    return {'job_pending':j_pending}


from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Registration
import threading
from datetime import timedelta, datetime

@receiver(post_save, sender=Registration)
def send_registration_notification(sender, instance, created, **kwargs):
    if created:
        subject = f'New Registration for {instance.event.title}'
        message = f'A new user, {instance.user.username}, has registered for your event: {instance.event.title}.'
        from_email = settings.EMAIL_HOST_USER
        recipient_list = [instance.event.organizer.email]
        
        send_mail(subject, message, from_email, recipient_list, fail_silently=False)
        

        def send_reminder_email():
            subject = f'Reminder: Your Event {instance.event.title} is Tomorrow!'
            message = f'Hi {instance.user.username},\n\nThis is a reminder that the event "{instance.event.title}" you registered for is happening tomorrow, on {instance.event.date.strftime("%B %d, %Y at %I:%M %p")}.'
            from_email = settings.EMAIL_HOST_USER
            recipient_list = [instance.user.email]
            send_mail(subject, message, from_email, recipient_list, fail_silently=False)


        time_to_remind = instance.event.date - timedelta(days=1)
        delay = (time_to_remind - datetime.now(tz=time_to_remind.tzinfo)).total_seconds()
        
        if delay > 0:
            threading.Timer(delay, send_reminder_email).start()
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from .models import Message

@receiver(post_save, sender=Message)
def notify_message_received(sender, instance, created, **kwargs):
    if created:
        # Отправляем уведомление получателю
        recipient = instance.chat.participant2 if instance.sender == instance.chat.participant1 else instance.chat.participant1
        
        send_mail(
            'Новое сообщение',
            f'Вы получили новое сообщение от {instance.sender.username}',
            'noreply@yourdomain.com',
            [recipient.email],
            fail_silently=True,
        )
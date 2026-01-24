from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import TransaksiDetail

@receiver(post_save, sender=TransaksiDetail)
def update_total_on_save(sender, instance, **kwargs):
    """Update total transaksi setiap kali detail item disimpan"""
    transaksi = instance.transaksi
    total = sum(item.subtotal for item in transaksi.items.all())
    transaksi.total_keseluruhan = total
    # Hindari infinite loop dengan update_fields
    transaksi.save(update_fields=['total_keseluruhan'])

@receiver(post_delete, sender=TransaksiDetail)
def update_total_on_delete(sender, instance, **kwargs):
    """Update total transaksi setiap kali detail item dihapus"""
    transaksi = instance.transaksi
    total = sum(item.subtotal for item in transaksi.items.all())
    transaksi.total_keseluruhan = total
    transaksi.save(update_fields=['total_keseluruhan'])
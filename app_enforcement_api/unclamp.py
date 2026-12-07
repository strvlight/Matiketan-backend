from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Enforcer, Ticket, EnforcerNotification
from .push import notify_ready_for_unclamp

FMT = '%b %d, %Y %I:%M %p'


def _fmt(dt):
    return timezone.localtime(dt).strftime(FMT) if dt else None


# Called by admin_mark_paid right after a settlement is saved.
# Only the enforcer who issued the ticket is notified.
def create_unclamp_notification(ticket):
    if not ticket.enforcer_id:
        return None
    n, created = EnforcerNotification.objects.get_or_create(
        ticket=ticket,
        type='ready_for_unclamp',
        defaults={
            'enforcer_id': ticket.enforcer_id,
            'title': 'Ready for unclamp',
            'message': f'Ticket {ticket.transaction_code} ({ticket.plate_number}) '
                       f'has been settled. You may now unclamp the vehicle.',
        },
    )
    if created:
        notify_ready_for_unclamp(n)
    return n


def _pin(ticket):
    """First evidence geotag of the ticket, used for the map."""
    e = (ticket.evidence
         .exclude(latitude__isnull=True)
         .exclude(longitude__isnull=True)
         .order_by('id').first())
    if not e:
        return None, None, ''
    return e.latitude, e.longitude, e.address


def notification_to_dict(n):
    t = n.ticket
    lat, lng, address = _pin(t)
    return {
        'id': n.id,
        'type': n.type,
        'title': n.title,
        'message': n.message,
        'created_at': _fmt(n.created_at),
        'is_read': n.read_at is not None,
        'ticket': {
            'id': t.id,
            'transaction_code': t.transaction_code,
            'plate_number': t.plate_number,
            'vehicle_type': t.vehicle_type,
            'vehicle_color': t.vehicle_color,
            'location': t.location,
            'date_paid': _fmt(t.date_paid),
            'clamp_status': t.clamp_status,
            'unclamped_at': _fmt(t.unclamped_at),
        },
        'latitude': lat,
        'longitude': lng,
        'address': address,
    }


def _me(request):
    return Enforcer.objects.filter(user=request.user).first()


# GET /api/notifications/
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_notifications(request):
    me = _me(request)
    if not me:
        return Response({'error': 'No enforcer.'}, status=status.HTTP_404_NOT_FOUND)
    qs = (EnforcerNotification.objects
          .filter(enforcer=me)
          .select_related('ticket')
          .prefetch_related('ticket__evidence')
          .order_by('-created_at')[:100])
    return Response([notification_to_dict(n) for n in qs])


# POST /api/notifications/<id>/read/
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_notification_read(request, notification_id):
    me = _me(request)
    n = EnforcerNotification.objects.filter(id=notification_id, enforcer=me).first()
    if not n:
        return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
    if not n.read_at:
        n.read_at = timezone.now()
        n.save(update_fields=['read_at'])
    return Response({'ok': True})


# POST /api/tickets/<id>/unclamp/   (the "Mark as unclamped" button)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def unclamp_ticket(request, ticket_id):
    me = _me(request)
    if not me:
        return Response({'error': 'No enforcer.'}, status=status.HTTP_404_NOT_FOUND)

    with transaction.atomic():
        try:
            t = Ticket.objects.select_for_update().get(id=ticket_id)
        except Ticket.DoesNotExist:
            return Response({'error': 'Ticket not found.'},
                            status=status.HTTP_404_NOT_FOUND)

        if t.enforcer_id != me.id:
            return Response({'error': 'Only the issuing enforcer can unclamp this vehicle.'},
                            status=status.HTTP_403_FORBIDDEN)
        if t.status != 'paid':
            return Response({'error': 'Ticket is not settled yet.'},
                            status=status.HTTP_400_BAD_REQUEST)

        if t.clamp_status != 'unclamped':
            t.clamp_status = 'unclamped'
            t.unclamped_at = timezone.now()
            t.unclamped_by = me
            t.save(update_fields=['clamp_status', 'unclamped_at', 'unclamped_by'])

        EnforcerNotification.objects.filter(
            ticket=t, enforcer=me, read_at__isnull=True
        ).update(read_at=timezone.now())

    return Response({
        'id': t.id,
        'transaction_code': t.transaction_code,
        'clamp_status': t.clamp_status,
        'unclamped_at': _fmt(t.unclamped_at),
        'message': 'Vehicle marked as unclamped.',
    })

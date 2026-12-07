from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    EnforcerViewSet, ViolationViewSet,
    TicketViewSet, DetectionViewSet, detect_from_image, get_detection_image, get_profile,
    login_view, logout_view, profile_photo, register_device,
    submit_ticket, get_tickets,
    lookup_plate, upload_evidence, upload_enforcer_signature,
    receive_detection, get_pending_detections,
    update_detection,
    get_declined_detections, get_decline_evidence, get_declined_detail,
    admin_login, admin_search_tickets, admin_mark_paid, admin_create_enforcer, admin_enforcer_photo,
    ticket_signature, admin_ticket_signature, admin_ticket_enforcer_signature,
    admin_profile, admin_profile_photo,
)
from .unclamp import list_notifications, mark_notification_read, unclamp_ticket

router = DefaultRouter()
router.register(r'enforcers', EnforcerViewSet)
router.register(r'violations', ViolationViewSet)
router.register(r'tickets', TicketViewSet)
router.register(r'detections', DetectionViewSet)


urlpatterns = [
    path('auth/login/', login_view, name='login'),
    path('auth/logout/', logout_view, name='logout'),
    path('submit-ticket/', submit_ticket, name='submit_ticket'),
    path('my-tickets/', get_tickets, name='get_tickets'),
    path('lookup-plate/', lookup_plate, name='lookup_plate'),
    path('tickets/<int:ticket_id>/evidence/', upload_evidence, name='upload_evidence'),
    path('tickets/<int:ticket_id>/signature/', upload_enforcer_signature, name='upload_enforcer_signature'),
    path('detections/receive/', receive_detection, name='receive_detection'),
    path('detections/pending/', get_pending_detections, name='pending_detections'),
    path('detections/<int:detection_id>/update/', update_detection, name='update_detection'),
    path('auth/admin-login/', admin_login, name='admin_login'),
    path('admin/tickets/search/', admin_search_tickets, name='admin_search_tickets'),
    path('admin/tickets/<int:ticket_id>/pay/', admin_mark_paid, name='admin_mark_paid'),
    path('admin/tickets/<int:ticket_id>/signature/', admin_ticket_signature, name='admin_ticket_signature'),
    path('admin/tickets/<int:ticket_id>/enforcer-signature/', admin_ticket_enforcer_signature, name='admin_ticket_enforcer_signature'),
    path('admin/enforcers/create/', admin_create_enforcer, name='admin_create_enforcer'),
    path('admin/enforcers/<int:enforcer_id>/photo/', admin_enforcer_photo, name='admin_enforcer_photo'),
    path('admin/profile/', admin_profile, name='admin_profile'),
    path('admin/profile/photo/', admin_profile_photo, name='admin_profile_photo'),
    path('detections/<int:detection_id>/image/', get_detection_image, name='detection_image'),
    path('detections/declined/', get_declined_detections, name='declined_detections'),
    path('detections/<int:detection_id>/evidence/', get_decline_evidence, name='decline_evidence'),
    path('detections/<int:detection_id>/declined-detail/', get_declined_detail, name='declined_detail'),
    path('devices/register/', register_device, name='register_device'),
    path('profile/', get_profile, name='profile'),
    path('profile/photo/', profile_photo, name='profile_photo'),
    path('detections/detect/', detect_from_image, name='detect_from_image'),
    path('tickets/<int:ticket_id>/signature/', ticket_signature, name='ticket_signature'),
    path('tickets/<int:ticket_id>/enforcer-signature/', upload_enforcer_signature, name='upload_enforcer_signature'),

    # Unclamp flow
    path('notifications/', list_notifications, name='list_notifications'),
    path('notifications/<int:notification_id>/read/', mark_notification_read, name='mark_notification_read'),
    path('tickets/<int:ticket_id>/unclamp/', unclamp_ticket, name='unclamp_ticket'),
] + router.urls

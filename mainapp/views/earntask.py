import logging

from django.db import Error as DjangoDbError
from django.shortcuts import render

from ..models import EarnTask
from ._coming_soon import coming_soon_or_none

logger = logging.getLogger(__name__)


def activeEarnTasksView(request):
    """
    Displays all active EarnTask records in descending timestamp order.
    io: request -> renders 'active_earn_tasks.html' with tasks context
    """
    db_ok = True
    try:
        # list() so a database error is raised (and caught) here, not mid-render.
        activeTasks = list(EarnTask.objects.filter(estatus="active").order_by('-timestamp'))
    except DjangoDbError as error:
        logger.warning("Database error fetching EarnTasks: %s", error)
        activeTasks = []
        db_ok = False

    if db_ok and not activeTasks:
        soon = coming_soon_or_none(request, "earntasks")
        if soon is not None:
            return soon
    return render(request, 'earnTasks/active_earn_tasks.html', {'tasks': activeTasks})

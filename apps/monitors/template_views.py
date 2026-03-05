"""Views de template do app monitors."""
from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, View

from apps.monitors.diff import split_diff, diff_stats
from apps.monitors.exceptions import InvalidIntervalException, MonitorNotFoundException
from apps.monitors.forms import MonitorForm
from apps.monitors.models import Monitor, MonitorChange
from apps.monitors.selectors import get_monitor, list_changes, list_monitors, get_change
from apps.monitors.services import (
    create_monitor,
    delete_monitor,
    reset_monitor_status,
    run_check,
)


class MonitorListView(LoginRequiredMixin, ListView):
    """Lista todos os monitors do usuário autenticado."""

    template_name = "monitors/list.html"
    context_object_name = "monitors"
    paginate_by = 20

    def get_queryset(self):
        return list_monitors(user=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = self.get_queryset()
        ctx["total"] = qs.count()
        ctx["changed_count"] = qs.filter(has_change=True).count()
        ctx["error_count"] = qs.filter(status="error").count()
        return ctx


class MonitorCreateView(LoginRequiredMixin, View):
    """Cria um novo monitor via formulário."""

    template_name = "monitors/create.html"

    def get(self, request):
        from django.shortcuts import render
        return render(request, self.template_name, {"form": MonitorForm()})

    def post(self, request):
        from django.shortcuts import render
        form = MonitorForm(request.POST)
        if form.is_valid():
            try:
                create_monitor(
                    url=form.cleaned_data["url"],
                    interval_seconds=form.cleaned_data["interval_seconds"],
                    name=form.cleaned_data.get("name", ""),
                    mode=form.cleaned_data.get("mode", "text"),
                    user=request.user,
                )
                messages.success(request, "Monitor criado com sucesso! O primeiro check será executado em breve.")
                return redirect("monitor-list")
            except InvalidIntervalException as exc:
                form.add_error("interval_seconds", str(exc))

        return render(request, self.template_name, {"form": form})


class MonitorDetailView(LoginRequiredMixin, DetailView):
    """Exibe detalhes do monitor e histórico de changes."""

    template_name = "monitors/detail.html"
    context_object_name = "monitor"

    def get_object(self):
        return get_object_or_404(Monitor, id=self.kwargs["pk"], user=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["changes"] = list_changes(monitor=self.object)[:20]
        return ctx


class MonitorDeleteView(LoginRequiredMixin, View):
    """Deleta um monitor após confirmação."""

    def post(self, request, pk):
        try:
            delete_monitor(monitor_id=pk, user=request.user)
            messages.success(request, "Monitor deletado com sucesso.")
        except MonitorNotFoundException:
            messages.error(request, "Monitor não encontrado.")
        return redirect("monitor-list")


class MonitorCheckView(LoginRequiredMixin, View):
    """Dispara verificação manual de um monitor."""

    def post(self, request, pk):
        monitor = get_object_or_404(Monitor, id=pk, user=request.user)
        try:
            change = run_check(monitor_id=str(monitor.id))
            if change:
                messages.warning(request, "⚠️ Mudança detectada! Confira o histórico de alterações.")
            else:
                messages.success(request, "✅ Verificação concluída — nenhuma mudança detectada.")
        except Exception as exc:
            messages.error(request, f"Erro ao verificar: {exc}")
        return redirect("monitor-detail", pk=pk)


class MonitorResetView(LoginRequiredMixin, View):
    """Reseta o status de mudança de um monitor."""

    def post(self, request, pk):
        try:
            reset_monitor_status(monitor_id=pk, user=request.user)
            messages.success(request, "Status resetado com sucesso.")
        except MonitorNotFoundException:
            messages.error(request, "Monitor não encontrado.")
        return redirect("monitor-detail", pk=pk)


class MonitorDiffView(LoginRequiredMixin, View):
    """Exibe o diff visual de uma mudança específica."""

    template_name = "monitors/diff.html"

    def get(self, request, pk, change_id):
        from django.shortcuts import render
        monitor = get_object_or_404(Monitor, id=pk, user=request.user)
        change = get_object_or_404(MonitorChange, id=change_id, monitor=monitor)

        rows = split_diff(change.old_html, change.new_html)
        stats = diff_stats(change.diff_content)

        return render(request, self.template_name, {
            "monitor": monitor,
            "change": change,
            "diff_rows": rows,
            "stats": stats,
        })


class MonitorSnapshotView(LoginRequiredMixin, View):
    """Exibe o snapshot inicial capturado pelo monitor."""

    template_name = "monitors/snapshot.html"

    def get(self, request, pk):
        from django.shortcuts import render
        monitor = get_object_or_404(Monitor, id=pk, user=request.user)
        return render(request, self.template_name, {"monitor": monitor})

from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Event, Registration
from .forms import EventSearchForm, EventCreationForm,CustomUserCreationForm
from datetime import datetime
from django.contrib.auth.decorators import login_required


class EventListView(ListView):
    model = Event
    template_name = 'event_list.html'
    context_object_name = 'events'
    ordering = ['date']
    paginate_by = 10
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        filter_option = self.request.GET.get('filter', 'upcoming')
        if filter_option == 'past':
            queryset = queryset.filter(date__lt=datetime.now()).order_by('-date')
        else:
            queryset = queryset.filter(date__gte=datetime.now()).order_by('date')
            
        search_form = EventSearchForm(self.request.GET)
        if search_form.is_valid():
            query = search_form.cleaned_data.get('query')
            if query:
                queryset = queryset.filter(title__icontains=query)
        
        return queryset
        
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = EventSearchForm(self.request.GET)
        context['filter_option'] = self.request.GET.get('filter', 'upcoming')
        return context


class EventDetailView(DetailView):
    model = Event
    template_name = 'event_detail.html'
    context_object_name = 'event'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['is_registered'] = Registration.objects.filter(event=self.object, user=self.request.user).exists()
        return context


class EventUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Event
    form_class = EventCreationForm
    template_name = 'update_event.html'
    
    def get_success_url(self):
        messages.success(self.request, 'Event updated successfully!')
        return reverse_lazy('event_detail', kwargs={'pk': self.object.pk})

    def test_func(self):
        event = self.get_object()
        return self.request.user == event.organizer


class EventDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Event
    template_name = 'delete_event.html'
    success_url = reverse_lazy('event_list')

    def test_func(self):
        event = self.get_object()
        return self.request.user == event.organizer

    def form_valid(self, form):
        messages.success(self.request, 'Event deleted successfully!')
        return super().form_valid(form)



@login_required
def create_event(request):
    if request.method == 'POST':
        form = EventCreationForm(request.POST, request.FILES) 
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()
            messages.success(request, 'Event created successfully!')
            return redirect('event_detail', pk=event.pk)
    else:
        form = EventCreationForm()
    return render(request, 'create_event.html', {'form': form})
    
@login_required
def register_for_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if event.organizer == request.user:
        messages.error(request, 'Organizers cannot register for their own event.')
        return redirect('event_detail', pk=event.pk)
    if request.method == 'POST':
        if not Registration.objects.filter(event=event, user=request.user).exists():
            Registration.objects.create(event=event, user=request.user, status='registered')
            messages.success(request, 'You have successfully registered for the event!')
    return redirect('event_detail', pk=event.pk)

@login_required
def unregister_from_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        registration = Registration.objects.filter(event=event, user=request.user)
        if registration.exists():
            registration.delete()
            messages.info(request, 'You have unregistered from the event.')
    return redirect('event_detail', pk=event.pk)


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})
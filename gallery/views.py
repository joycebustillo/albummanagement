from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .models import Photo, Album
from .forms import PhotoForm, AlbumForm
import cloudinary.uploader


class PhotoListView(ListView):
    model = Photo
    template_name = 'gallery/home.html'
    context_object_name = 'photos'
    paginate_by = 12

    def get_queryset(self):
        q = self.request.GET.get('q', '')
        album_id = self.request.GET.get('album')
        qs = Photo.objects.select_related('album', 'uploaded_by')
        if album_id:
            qs = qs.filter(album_id=album_id)
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = PhotoForm()
        ctx['query'] = self.request.GET.get('q', '')
        ctx['albums'] = Album.objects.all()
        ctx['active_album'] = self.request.GET.get('album')
        return ctx


class AlbumListView(ListView):
    model = Album
    template_name = 'gallery/album_list.html'
    context_object_name = 'albums'
    paginate_by = 12

    def get_queryset(self):
        q = self.request.GET.get('q', '')
        qs = Album.objects.select_related('owner')
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        return qs


class AlbumDetailView(DetailView):
    model = Album
    template_name = 'gallery/album_detail.html'
    context_object_name = 'album'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['photos'] = self.object.photos.all()
        return ctx


class PhotoCreateView(LoginRequiredMixin, CreateView):
    model = Photo
    form_class = PhotoForm
    success_url = reverse_lazy('photo_list')

    def form_valid(self, form):
        form.instance.uploaded_by = self.request.user
        response = super().form_valid(form)
        if form.instance.image and form.instance.album_id:
            try:
                cloudinary.uploader.add_tag(
                    [f"album_{form.instance.album_id}", 'album'],
                    form.instance.image.public_id
                )
            except Exception:
                pass
        return response


class PhotoEditPermissionMixin(UserPassesTestMixin):
    def test_func(self):
        photo = self.get_object()
        user = self.request.user
        album = photo.album
        return (user and user.is_authenticated) and (
            photo.uploaded_by == user or album.owner == user or user in album.admins.all() or user.is_staff
        )


class PhotoUpdateView(LoginRequiredMixin, PhotoEditPermissionMixin, UpdateView):
    model = Photo
    form_class = PhotoForm
    template_name = 'gallery/edit.html'
    success_url = reverse_lazy('photo_list')
    context_object_name = 'photo'

    def form_valid(self, form):
        original_photo = self.get_object()
        old_album_id = original_photo.album_id
        response = super().form_valid(form)
        new_album_id = form.instance.album_id
        if form.instance.image:
            try:
                if old_album_id and old_album_id != new_album_id:
                    cloudinary.uploader.remove_tag(f"album_{old_album_id}", form.instance.image.public_id)
                cloudinary.uploader.add_tag(
                    [f"album_{new_album_id}", 'album'],
                    form.instance.image.public_id
                )
            except Exception:
                pass
        return response


class PhotoDeleteView(LoginRequiredMixin, PhotoEditPermissionMixin, DeleteView):
    model = Photo
    template_name = 'gallery/delete.html'
    success_url = reverse_lazy('photo_list')
    context_object_name = 'photo'

    def delete(self, request, *args, **kwargs):
        obj = self.get_object()
        title = obj.title
        if obj.image:
            try:
                cloudinary.uploader.destroy(obj.image.public_id)
            except Exception:
                pass
        messages.success(request, f"'{title}' was completely deleted.")
        return super().delete(request, *args, **kwargs)


class AlbumCreateView(LoginRequiredMixin, CreateView):
    model = Album
    form_class = AlbumForm
    success_url = reverse_lazy('photo_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        form.instance.admins.add(self.request.user)
        return response


def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('photo_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

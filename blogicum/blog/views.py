from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post, User

POSTS_PER_PAGE = 10


def prepare_posts(posts, published_only=True):
    posts = posts.select_related('author', 'location', 'category')
    if published_only:
        posts = posts.filter(
            is_published=True, category__is_published=True,
            pub_date__lte=timezone.now(),
        )
    return posts.annotate(
        comment_count=Count('comments')
    ).order_by(*Post._meta.ordering)


def paginate(request, posts):
    return Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get('page'))


def index(request):
    posts = prepare_posts(Post.objects.all())
    return render(request, 'blog/index.html', {
        'page_obj': paginate(request, posts),
    })


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True,
    )
    posts = prepare_posts(category.posts.all())
    return render(request, 'blog/category.html', {
        'category': category, 'page_obj': paginate(request, posts),
    })


def profile(request, username):
    author = get_object_or_404(User, username=username)
    posts = prepare_posts(
        author.posts.all(), published_only=request.user != author,
    )
    return render(request, 'blog/profile.html', {
        'profile': author, 'page_obj': paginate(request, posts),
    })


@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if form.is_valid():
        author = form.save()
        return redirect('blog:profile', author.username)
    return render(request, 'blog/user.html', {'form': form})


def show_post(request, post, form):
    return render(request, 'blog/detail.html', {
        'post': post, 'form': form,
        'comments': post.comments.select_related('author'),
    })


def post_detail(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        post = get_object_or_404(prepare_posts(Post.objects.all()), pk=post_id)
    return show_post(request, post, CommentForm())


@login_required
def post_form(request, post_id=None):
    post = get_object_or_404(Post, pk=post_id) if post_id is not None else None
    if post and request.user != post.author:
        return redirect('blog:post_detail', post_id)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if form.is_valid():
        form.instance.author = request.user
        saved = form.save()
        if post_id:
            return redirect('blog:post_detail', saved.pk)
        return redirect('blog:profile', request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id, author=request.user)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', request.user.username)
    return render(request, 'blog/create.html', {
        'form': PostForm(instance=post),
    })


@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        post = get_object_or_404(prepare_posts(Post.objects.all()), pk=post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        form.instance.post = post
        form.instance.author = request.user
        form.save()
        return redirect('blog:post_detail', post_id)
    return show_post(request, post, form)


@login_required
def change_comment(request, post_id, comment_id, delete=False):
    comment = get_object_or_404(
        Comment, pk=comment_id, post_id=post_id, author=request.user,
    )
    if delete:
        if request.method == 'POST':
            comment.delete()
            return redirect('blog:post_detail', post_id)
        return render(request, 'blog/comment.html', {'comment': comment})
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id)
    return render(request, 'blog/comment.html', {
        'comment': comment, 'form': form,
    })

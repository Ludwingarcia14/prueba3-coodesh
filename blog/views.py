from django.shortcuts import render, redirect, get_object_or_404
from .forms import Add_New, Edit_Article
from datetime import datetime
from blog import utils
from .models import Article

def to_dict(article):
    return {
        "SrNo": article.id,
        "Heading": article.heading,
        "Date": article.date,
        "Content": article.content,
        "Created_by": article.created_by
    }

def homePage(request):
    articles = Article.objects.all()
    details = [to_dict(a) for a in articles]
    return render(request, "home.html", {"details_val": details})


def articlePage(request, id):
    article_obj = get_object_or_404(Article, id=id)
    article = to_dict(article_obj)
    return render(request, "article.html", {"article": article})


@utils.basic_auth
def adminPage(request):
    articles = Article.objects.filter(created_by=request.get_user_name)
    values = [to_dict(a) for a in articles]
    return render(request, "admin_page.html", {"detail_val": values})


@utils.basic_auth
def editPage(request, id):
    article_obj = get_object_or_404(Article, id=id)

    if request.method == "POST":
        edit_form = Edit_Article(request.POST)
        if edit_form.is_valid():
            article_obj.heading = edit_form.cleaned_data['title']
            article_obj.content = edit_form.cleaned_data['content']
            article_obj.save()
        return redirect("/")
        
    edit_form = Edit_Article()
    edit_form.custom(obj=to_dict(article_obj))
    date = article_obj.date
    
    return render(request, "edit.html", {"edit_article": edit_form, "id": id, "date": date})


@utils.basic_auth
def newPage(request):
    new_form = Add_New()
    formatted = datetime.now().strftime("%B %d, %Y")

    if request.method == "POST":
        new_form = Add_New(request.POST)
        if new_form.is_valid():
            title = new_form.cleaned_data['title']
            content = new_form.cleaned_data['content']
            
            Article.objects.create(
                heading=title,
                date=formatted,
                content=content,
                created_by=request.get_user_name
            )
            return redirect('/admin_page')
            
    return render(request, "new.html", {"new_form": new_form, "formatted": formatted})


@utils.basic_auth
def deletePage(request, id):
    article_obj = get_object_or_404(Article, id=id)
    article_obj.delete()
    return redirect('/admin_page')
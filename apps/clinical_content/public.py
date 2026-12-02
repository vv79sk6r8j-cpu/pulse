from django.shortcuts import render
from django.http import Http404
from .blocks import TheoryBlocks

def render_article(request,revision,material):
    from apps.relations.public_links import related_materials
    related = related_materials('clinical_content', material)
    snapshot=revision.snapshot
    modes=[mode for mode in ("clinical","study") if snapshot.get(mode+"_enabled",False)]
    if not modes:
        raise Http404
    mode=request.GET.get("mode","clinical")
    if mode not in modes:
        mode=modes[0]
    content=TheoryBlocks(required=False).to_python(snapshot.get(mode,[]))
    from apps.core.sections.models import Section
    from apps.core.sections.navigation import navigation_items
    return render(request,"clinical_content/article.html",{"material":material,"revision":revision,"snapshot":snapshot,"modes":modes,"mode":mode,"content":content,"public":True,"section":Section.objects.get(key="clinical_content"),"navigation":navigation_items(),"related":related})

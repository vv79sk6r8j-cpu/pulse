from django.contrib.auth.decorators import permission_required
from django.shortcuts import render
from django.http import Http404
from .editorial import RevisionRecord
from .comparison import compare_revisions

@permission_required("relations.view_revisionrecord", raise_exception=True)
def compare_view(request, namespace, material_id):
    revisions = list(RevisionRecord.objects.filter(namespace=namespace,material_id=material_id).order_by("-created_at","-pk"))
    if not revisions:
        raise Http404
    default_left = next((r for r in revisions if r.status == "published"), revisions[-1])
    default_right = revisions[0]
    by_id = {str(r.pk):r for r in revisions}
    left = by_id.get(request.GET.get("left",str(default_left.pk)))
    right = by_id.get(request.GET.get("right",str(default_right.pk)))
    if left is None or right is None:
        raise Http404
    result = compare_revisions(left.pk,right.pk,request.user)
    mode = request.GET.get("mode", "parallel")
    if mode not in ("parallel", "unified"):
        mode = "parallel"
    return render(request,"relations/compare.html",{"revisions":revisions,"left":left,"right":right,"result":result,"mode":mode})

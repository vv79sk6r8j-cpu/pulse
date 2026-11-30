from django.contrib.auth import get_user_model
from apps.clinical_content.models import Article
from apps.relations.services import create_revision, transition_revision, publish_revision
actor=get_user_model().objects.create_superuser(username="browser-ci",password="ci-only-browser-password")
article=Article.objects.create(title="Browser test article",slug="browser-ci-article",published=False)
snapshot={"title":article.title,"description":"Browser fixture","clinical_enabled":True,"study_enabled":True,"clinical":[{"type":"heading","value":{"text":"Clinical browser marker","level":"h2"}}],"study":[{"type":"heading","value":{"text":"Study browser marker","level":"h2"}}],"sources":[]}
revision=create_revision("clinical_content",article.pk,"patch",actor,snapshot,"Initial")
transition_revision(revision.pk,"review",actor)
transition_revision(revision.pk,"validated",actor)
publish_revision(revision.pk,actor)

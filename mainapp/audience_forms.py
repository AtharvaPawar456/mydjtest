"""
Form plumbing for the audience fields (Task 16): checkbox groups in the Django
admin and in the site's own add/edit-product forms, stored as comma-separated
slugs on ProductBase.audience / levels / branches / project_types.
"""
from django import forms

from .audience_data import (
    AUDIENCES,
    BRANCHES,
    COLLEGE_LEVELS,
    SCHOOL_LEVELS,
    SCHOOL_PROJECT_TYPES,
    split_slugs,
)

AUDIENCE_FIELD_GROUPS = [
    # (model field, form/POST name, heading, items)
    ("audience", "audience", "Audience", AUDIENCES),
    ("levels", "levels", "Levels", COLLEGE_LEVELS + SCHOOL_LEVELS),
    ("branches", "branches", "College branches", BRANCHES),
    ("project_types", "project_types", "School project types", SCHOOL_PROJECT_TYPES),
]


def _choices(items):
    return [(it["slug"], it["label"]) for it in items]


def _clean(values, items) -> str:
    allowed = [it["slug"] for it in items]
    chosen = set(v.strip().lower() for v in values if v)
    return ",".join(s for s in allowed if s in chosen)  # canonical order


def read_audience_post(post) -> dict:
    """POST (checkbox lists) -> {model_field: 'slug,slug'}; unknown slugs dropped."""
    return {
        field: _clean(post.getlist(name), items)
        for field, name, _heading, items in AUDIENCE_FIELD_GROUPS
    }


def audience_form_groups(product=None) -> list:
    """Template data for _audience_fields.html: groups with checked state."""
    groups = []
    for field, name, heading, items in AUDIENCE_FIELD_GROUPS:
        current = set(split_slugs(getattr(product, field, "") if product is not None else
                                  ("college" if field == "audience" else "")))
        groups.append({
            "name": name,
            "heading": heading,
            "options": [{"slug": it["slug"], "label": it["label"], "checked": it["slug"] in current}
                        for it in items],
        })
    return groups


class _SlugListField(forms.MultipleChoiceField):
    widget = forms.CheckboxSelectMultiple


class AudienceAdminForm(forms.ModelForm):
    """Admin form: the four comma-separated fields edited as checkbox groups."""

    audience = _SlugListField(choices=_choices(AUDIENCES), required=False)
    levels = _SlugListField(choices=_choices(COLLEGE_LEVELS + SCHOOL_LEVELS), required=False)
    branches = _SlugListField(choices=_choices(BRANCHES), required=False)
    project_types = _SlugListField(choices=_choices(SCHOOL_PROJECT_TYPES), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance is not None and self.instance.pk:
            for field, *_ in AUDIENCE_FIELD_GROUPS:
                self.initial[field] = split_slugs(getattr(self.instance, field, ""))

    def _clean_group(self, field):
        items = next(g[3] for g in AUDIENCE_FIELD_GROUPS if g[0] == field)
        return _clean(self.cleaned_data.get(field) or [], items)

    def clean_audience(self):
        return self._clean_group("audience")

    def clean_levels(self):
        return self._clean_group("levels")

    def clean_branches(self):
        return self._clean_group("branches")

    def clean_project_types(self):
        return self._clean_group("project_types")

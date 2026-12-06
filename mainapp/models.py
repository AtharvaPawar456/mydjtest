from django.db import models
from django.urls import reverse
from django.utils.text import slugify


def url_slug(text, fallback="item", max_length=60):
    """
    Readable URL slug for detail pages, e.g. "Smart Pill Reminder" ->
    "smart-pill-reminder". Computed from the title (not stored), so renaming an
    item changes its slug and the old slugged URL 301-redirects to the new one.
    """
    raw = "" if text in (None, "*") else str(text)
    slug = slugify(raw)[:max_length].strip("-")
    return slug or fallback


class TeamMember(models.Model):
    devid           = models.AutoField(primary_key=True)
    name            = models.TextField(default="*")
    role            = models.TextField(default="*")
    experience      = models.TextField(default="*")
    linkedin_url    = models.URLField(max_length=200, blank=True, null=True)
    github_url      = models.URLField(max_length=200, blank=True, null=True)
    photo_base64    = models.TextField(default="*")
    metadata        = models.TextField(default="*")
    timestamp       = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.devid} | {self.name} | {self.role}"


class InternDetails(models.Model):
    internid        = models.AutoField(primary_key=True)
    
    name            = models.TextField(default="*")
    role            = models.TextField(default="*")
    experience      = models.TextField(default="*")
    linkedin_url    = models.URLField(max_length=200, blank=True, null=True)
    github_url      = models.URLField(max_length=200, blank=True, null=True)
    photo_base64    = models.TextField(default="*")
    metadata        = models.TextField(default="*") # safe HTML
    
    applicationlink = models.TextField(default="*")
    certificatelink = models.TextField(default="*")

    is_stipend = models.BooleanField(
        default=False,
        help_text="Toggle ON for stipend (paid) internship; OFF for unstipend (unpaid).",
    )
    
    timestamp       = models.DateTimeField(auto_now_add=True)

    @property
    def url_slug(self) -> str:
        return url_slug(self.name, fallback="intern")

    def get_absolute_url(self) -> str:
        return reverse(
            "intern_profile",
            kwargs={"intern_id": self.internid, "slug": self.url_slug},
        )

    def __str__(self):
        pay = "stipend" if self.is_stipend else "unstipend"
        return f"{self.internid} | {self.name} | {self.role} | {pay}"


class InternOpportunity(models.Model):
    """Open internship roles for /internship/opportunities/ (seeded from intern-ops.txt)."""

    opid = models.PositiveIntegerField(
        primary_key=True,
        help_text="Stable catalog ID from intern-ops.txt.",
    )
    title = models.TextField(default="*")
    track = models.TextField(default="*")
    mode = models.TextField(default="*")
    duration = models.TextField(default="*")
    stipend = models.TextField(default="*")
    is_stipend = models.BooleanField(
        default=False,
        help_text="Toggle ON for stipend (paid); OFF for unstipend (unpaid).",
    )
    skills = models.TextField(default="*")
    description = models.TextField(default="*")
    is_visible = models.BooleanField(
        default=True,
        help_text="If unchecked, hidden from the public list. In intern-ops.txt: | = visible, - = hide.",
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["opid"]
        verbose_name_plural = "intern opportunities"

    def __str__(self):
        vis = "visible" if self.is_visible else "hidden"
        pay = "stipend" if self.is_stipend else "unstipend"
        return f"{self.opid} | {self.title} | {self.track} | {pay} | {vis}"


# --------

class Homeimgs(models.Model):
    hiid            = models.AutoField(primary_key=True)

    imgtitle        = models.TextField(
        default="*",
        help_text='Public visibility: set a real title to show on hero/gallery. Empty or "*" hides the image.',
    )
    imglink         = models.TextField(
        default="*",
        help_text='Image URL. Empty or "*" is treated as missing and excluded from public pages.',
    )
    timestamp       = models.DateTimeField(auto_now_add=True)

    @staticmethod
    def is_placeholder(value) -> bool:
        """True when value is blank or the '*' placeholder."""
        return (value or "").strip() in ("", "*")

    @property
    def is_visible(self) -> bool:
        """Visible on public pages when imgtitle is set (not empty / '*')."""
        return not self.is_placeholder(self.imgtitle)

    @classmethod
    def public_qs(cls):
        """
        Hero + gallery queryset: real title (visible) and real image link.
        Hide rule: imgtitle is "" or "*" → not shown.
        """
        return (
            cls.objects.exclude(imgtitle__in=["", "*"])
            .exclude(imglink__in=["", "*"])
            .order_by("-timestamp")
        )

    def __str__(self):
        vis = "visible" if self.is_visible else "hidden"
        return f"{self.hiid} | {self.imgtitle} | {vis}"



class ProductCategory(models.Model):
    """
    Catalog categories for projects (Software, Hardware, …).
    Kept in a separate table so free-text productcat values do not drift.
    """

    catid = models.AutoField(primary_key=True)
    name = models.CharField(max_length=64, unique=True, help_text="Display name, e.g. Software")
    slug = models.SlugField(
        max_length=64,
        unique=True,
        help_text="URL key, e.g. software (used as ?productcat=software)",
    )
    legacy_slugs = models.TextField(
        blank=True,
        default="",
        help_text="Comma-separated old productcat values (e.g. softwareprojects,kidsscience).",
    )
    hashtags = models.TextField(
        blank=True,
        default="",
        help_text="Comma-separated sub-category hashtags shown as quick filters.",
    )
    description = models.TextField(blank=True, default="")
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "product categories"

    def __str__(self) -> str:
        return f"{self.catid} | {self.name} ({self.slug})"

    @property
    def legacy_slug_list(self) -> list[str]:
        return [s.strip().lower() for s in (self.legacy_slugs or "").split(",") if s.strip()]

    @property
    def hashtag_list(self) -> list[str]:
        return [t.strip() for t in (self.hashtags or "").split(",") if t.strip()]

    def matches_query(self, value: str) -> bool:
        """True if value is this category's slug or a legacy slug."""
        v = (value or "").strip().lower()
        if not v:
            return False
        if v == self.slug.lower():
            return True
        return v in self.legacy_slug_list


class ProductBase(models.Model):
    """
    Shared project fields. Concrete per-category tables inherit this abstract base
    so Software / Hardware / … stay in separate models instead of one mixed ProductInfo table.
    """

    prodid = models.AutoField(primary_key=True)
    productname = models.TextField(default="*")
    mainimgbasetxt = models.TextField(default="*")
    prodtags = models.TextField(default="*")
    prodcost = models.TextField(default="*")
    highlighttitle = models.TextField(default="*")
    prodinfo = models.TextField(default="*")
    gallery = models.TextField(default="*")  # ; separated image links
    ytlinks = models.TextField(default="*")
    # Component photos (BOM / parts): same format as gallery
    components = models.TextField(
        default="*",
        help_text=(
            "Semicolon-separated component image URLs. "
            "Optional label: Label|https://example.com/part.jpg"
        ),
    )
    # Project docs (ppt/pptx/pdf/doc/docx/…): semicolon-separated URLs.
    # Optional label per entry: "Project Report|https://…/file.pdf"
    documents = models.TextField(
        default="*",
        help_text=(
            "Semicolon-separated document URLs (ppt, pptx, pdf, doc, docx, xls, xlsx, …). "
            "Optional label: Label|https://example.com/file.pdf"
        ),
    )

    DIFFICULTY_BEGINNER = "beginner"
    DIFFICULTY_INTERMEDIATE = "intermediate"
    DIFFICULTY_ADVANCED = "advanced"
    DIFFICULTY_CHOICES = [
        (DIFFICULTY_BEGINNER, "Beginner"),
        (DIFFICULTY_INTERMEDIATE, "Intermediate"),
        (DIFFICULTY_ADVANCED, "Advanced"),
    ]
    difficulty = models.CharField(
        max_length=16,
        choices=DIFFICULTY_CHOICES,
        default=DIFFICULTY_INTERMEDIATE,
        help_text="How much prior experience this guide assumes.",
    )
    est_time_hours = models.TextField(
        default="*",
        help_text='Free-text estimated build time, e.g. "4-6 hrs". "*" means unset.',
    )
    is_premium = models.BooleanField(
        default=False,
        help_text="ON = premium guide (prodcost shown as its price). OFF = free guide.",
    )

    also_in_categories = models.CharField(
        max_length=200,
        blank=True,
        default="",
        help_text=(
            "Comma-separated extra category slugs this project is also listed under, "
            "e.g. 'hardware' on an electrical project. The row lives in one table only."
        ),
    )

    # --- Audience taxonomy (Task 16). Comma-separated slugs from audience_data.py.
    audience = models.CharField(
        max_length=40,
        blank=True,
        default="college",
        help_text="Who this project is for: 'college', 'school' or 'college,school'.",
    )
    levels = models.CharField(
        max_length=200,
        blank=True,
        default="",
        help_text=(
            "Comma-separated level slugs. College: diploma, be, final-year, pg. "
            "School: class-1-4, class-5-7, class-8-10, class-11-12."
        ),
    )
    branches = models.CharField(
        max_length=200,
        blank=True,
        default="",
        help_text=(
            "Comma-separated college branch slugs: computer-it, ai-ds, extc-ece, electrical, "
            "mechanical, instrumentation, civil, automobile, biomedical."
        ),
    )
    project_types = models.CharField(
        max_length=200,
        blank=True,
        default="",
        help_text=(
            "School projects only, comma-separated: science-experiment, working-model, "
            "craft-art, simple-electronics, coding-for-kids."
        ),
    )

    timestamp = models.DateTimeField(auto_now_add=True)

    # Set on each concrete subclass
    category_slug = ""
    category_name = ""

    class Meta:
        abstract = True
        ordering = ["-timestamp"]

    def __str__(self) -> str:
        return (
            f"{self.prodid} | {self.productname} | {self.category_name} | "
            f"Added:{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
        )

    @property
    def url_slug(self) -> str:
        return url_slug(self.productname, fallback="project")

    def get_absolute_url(self) -> str:
        """Canonical detail URL: /productinfo/<category>/<id>-<slug>/."""
        return reverse(
            "productinfo",
            kwargs={
                "category_slug": self.category_slug,
                "prod_id": self.prodid,
                "slug": self.url_slug,
            },
        )

    @property
    def productcat(self) -> str:
        """Canonical category slug (template/API compatibility)."""
        return self.category_slug

    @property
    def category_label(self) -> str:
        return self.category_name or self.category_slug

    @property
    def also_in_slugs(self) -> list:
        return [s.strip().lower() for s in (self.also_in_categories or "").split(",") if s.strip()]

    # --- Audience helpers (Task 16)
    @property
    def audience_list(self) -> list:
        from .audience_data import split_slugs
        return split_slugs(self.audience)

    @property
    def level_list(self) -> list:
        from .audience_data import split_slugs
        return split_slugs(self.levels)

    @property
    def branch_list(self) -> list:
        from .audience_data import split_slugs
        return split_slugs(self.branches)

    @property
    def project_type_list(self) -> list:
        from .audience_data import split_slugs
        return split_slugs(self.project_types)

    @property
    def level_labels(self) -> list:
        from .audience_data import label_for
        return [label_for(s) for s in self.level_list]

    @property
    def branch_labels(self) -> list:
        from .audience_data import label_for
        return [label_for(s) for s in self.branch_list]

    @property
    def is_school(self) -> bool:
        return "school" in self.audience_list

    # --- Main image with branded-cover fallback (Task 18)
    @property
    def is_placeholder_image(self) -> bool:
        from .covers import is_placeholder
        return is_placeholder(self.mainimgbasetxt)

    @property
    def display_image(self) -> str:
        """
        The image to show for this project: the real main image when there is
        one, else its generated branded cover (static, hashed URL), else the
        original value (placeholder) when no cover file exists yet.
        """
        if not self.is_placeholder_image:
            return self.mainimgbasetxt
        from django.templatetags.static import static
        from .covers import cover_file, cover_static_path
        if cover_file(self.category_slug, self.prodid).exists():
            try:
                return static(cover_static_path(self.category_slug, self.prodid))
            except ValueError:
                # Manifest storage without a collected manifest entry (e.g. a
                # cover generated after the last collectstatic): plain URL.
                from django.conf import settings
                return "/" + settings.STATIC_URL.strip("/") + "/" + cover_static_path(self.category_slug, self.prodid)
        return self.mainimgbasetxt


class Project_Software(ProductBase):
    category_slug = "software"
    category_name = "Software"

    class Meta(ProductBase.Meta):
        verbose_name = "Project Software"
        verbose_name_plural = "Project Software"


class Project_Hardware(ProductBase):
    category_slug = "hardware"
    category_name = "Hardware"

    class Meta(ProductBase.Meta):
        verbose_name = "Project Hardware"
        verbose_name_plural = "Project Hardware"


class Project_Mechanical(ProductBase):
    category_slug = "mechanical"
    category_name = "Mechanical"

    class Meta(ProductBase.Meta):
        verbose_name = "Project Mechanical"
        verbose_name_plural = "Project Mechanical"


class Project_Electrical(ProductBase):
    category_slug = "electrical"
    category_name = "Electrical"

    class Meta(ProductBase.Meta):
        verbose_name = "Project Electrical"
        verbose_name_plural = "Project Electrical"


class Project_Simulation(ProductBase):
    category_slug = "simulation"
    category_name = "Simulation"

    class Meta(ProductBase.Meta):
        verbose_name = "Project Simulation"
        verbose_name_plural = "Project Simulation"


class Project_Science(ProductBase):
    category_slug = "science"
    category_name = "Science"

    class Meta(ProductBase.Meta):
        verbose_name = "Project Science"
        verbose_name_plural = "Project Science"


class Project_Craft(ProductBase):
    category_slug = "craft"
    category_name = "Craft"

    class Meta(ProductBase.Meta):
        verbose_name = "Project Craft"
        verbose_name_plural = "Project Craft"


class ProductInfo(models.Model):
    """
    Legacy unified product table — kept only until data is split into the
    per-category models above, then removed in a follow-up migration.
    """

    prodid = models.AutoField(primary_key=True)
    productname = models.TextField(default="*")
    productcat = models.TextField(default="*")
    category = models.ForeignKey(
        ProductCategory,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="products",
        help_text="Legacy FK — prefer per-category product models.",
    )
    mainimgbasetxt = models.TextField(default="*")
    prodtags = models.TextField(default="*")
    prodcost = models.TextField(default="*")
    highlighttitle = models.TextField(default="*")
    prodinfo = models.TextField(default="*")
    gallery = models.TextField(default="*")
    ytlinks = models.TextField(default="*")
    components = models.TextField(
        default="*",
        help_text="Semicolon-separated component image URLs (optional Label|URL).",
    )
    documents = models.TextField(
        default="*",
        help_text=(
            "Semicolon-separated document URLs (ppt, pdf, doc, …). "
            "Optional label: Label|https://example.com/file.pdf"
        ),
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.prodid} | {self.productname} | {self.productcat}"


class YTvideos(models.Model):
    ytid           = models.AutoField(primary_key=True)
    
    videotitle    = models.TextField(default="*")
    videolink        = models.TextField(default="*")
    timestamp       = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.ytid} | {self.videotitle} | {self.videolink}"


class EarnTask(models.Model):
    etid = models.AutoField(primary_key=True)

    etitle = models.TextField(default="*")
    eamount = models.TextField(default="*")
    edescribe = models.TextField(default="*")
    estatus = models.TextField(default="active")
    eimglink = models.TextField(default="*")
    eseatscap = models.TextField(default="*")
    emetadata = models.TextField(default="*")
    
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        """String representation: id, title, and timestamp"""
        return f"{self.etid} | {self.etitle} | Added: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"


class AccessoriesProd(models.Model):
    apid = models.AutoField(primary_key=True)

    aptitle     = models.TextField(default="*")
    apheader    = models.TextField(default="*")
    apdesc      = models.TextField(default="*")
    apprice     = models.TextField(default="*")
    apsale      = models.TextField(default="*")
    apimglink   = models.TextField(default="*")
    aptag       = models.TextField(default="*")

    timestamp   = models.DateTimeField(auto_now_add=True)

    @property
    def url_slug(self) -> str:
        return url_slug(self.aptitle, fallback="accessory")

    def get_absolute_url(self) -> str:
        return reverse("accessories_view", kwargs={"apid": self.apid, "slug": self.url_slug})

    def __str__(self) -> str:
        """Return a string representation of this object."""
        return (
            f"{self.apid} | {self.aptitle} | {self.apprice} | "
            f"Added:{self.timestamp.strftime('%d-%m-%Y')}"
        )


class AicontentProd(models.Model):
    aiid = models.AutoField(primary_key=True)

    aititle     = models.TextField(default="*")
    aiheader    = models.TextField(default="*")
    aidesc      = models.TextField(default="*")
    aiprice     = models.TextField(default="*")
    aisale      = models.TextField(default="*")
    aiimglink   = models.TextField(default="*")
    aitag       = models.TextField(default="*")

    timestamp   = models.DateTimeField(auto_now_add=True)

    @property
    def url_slug(self) -> str:
        return url_slug(self.aititle, fallback="ai-content")

    def get_absolute_url(self) -> str:
        return reverse("aicontentview", kwargs={"aiid": self.aiid, "slug": self.url_slug})

    def __str__(self) -> str:
        return (f"{self.aiid} | {self.aititle} | {self.aiprice} | Added:{self.timestamp.strftime('%d-%m-%Y')}")





class Businesswebinfo(models.Model):
    bid         = models.AutoField(primary_key=True)
    bname       = models.TextField(default="*")
    bcat        = models.TextField(default="*")
    bmainimg    = models.TextField(default="*")
    btags       = models.TextField(default="*")#, seprated image.links
    
    bhighlight  = models.TextField(default="*")
    binfo       = models.TextField(default="*")
    bownerimgs  = models.TextField(default="*") #; seprated image.links
    
    bgallery    = models.TextField(default="*") #; seprated image.links
    bytlinks    = models.TextField(default="*") #; seprated image.links
    bweblinks   = models.TextField(default="*") #; seprated image.links

    is_visible  = models.BooleanField(
        default=True,
        help_text="If unchecked/hidden, shop is hidden from the public directory.",
    )
    
    btimestamp  = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        vis = "visible" if self.is_visible else "hidden"
        return f"{self.bid} | {self.bname} | {self.bcat} | {vis} | {self.btimestamp.strftime('%d-%m-%Y %H:%M:%S')}"
    















# --------------------------------------------------------------------------
# Workshops (Task 17): on-campus workshops for colleges and schools.
# --------------------------------------------------------------------------

class Workshop(models.Model):
    """A hands-on workshop HandMadeProjects can run at a college or school."""

    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=160)
    tagline = models.CharField(max_length=300, blank=True, default="")
    # Same comma-separated slug convention as ProductBase (see audience_data.py).
    audience = models.CharField(max_length=40, default="college",
                                help_text="'college' or 'school'.")
    levels = models.CharField(max_length=200, blank=True, default="",
                              help_text="Comma-separated level slugs (audience_data.py).")
    branches = models.CharField(max_length=200, blank=True, default="",
                                help_text="Comma-separated college branch slugs; empty for school.")
    topic_tags = models.JSONField(default=list, blank=True)
    duration_minutes = models.PositiveSmallIntegerField(
        default=45, help_text="Session length in minutes (short, single-topic sessions: 40–60).")
    mode = models.JSONField(default=list, blank=True, help_text='e.g. ["on-campus", "hybrid"].')
    batch_min = models.PositiveIntegerField(default=0)
    batch_max = models.PositiveIntegerField(default=0)
    prerequisites = models.JSONField(default=list, blank=True)
    overview = models.TextField(blank=True, default="")
    modules = models.JSONField(default=list, blank=True,
                               help_text='List of {"title", "duration_min", "topics": [...]}; breaks have no topics.')
    hands_on_lab = models.JSONField(default=dict, blank=True, help_text='{"title", "description"}')
    what_students_build = models.JSONField(default=list, blank=True)
    take_home = models.JSONField(default=list, blank=True)
    learning_outcomes = models.JSONField(default=list, blank=True)
    tools_software = models.JSONField(default=list, blank=True)
    hardware_kit_per_team = models.JSONField(default=list, blank=True)
    institution_requirements = models.JSONField(default=list, blank=True)
    trainer_notes = models.JSONField(default=dict, blank=True,
                                     help_text="Internal only — never shown on the public site.")
    follow_on_projects = models.JSONField(default=list, blank=True,
                                          help_text="Exact project titles from the catalogue.")
    faq = models.JSONField(default=list, blank=True, help_text='List of {"q", "a"}.')
    image = models.URLField(max_length=500, blank=True, default="")
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self) -> str:
        return f"{self.title} ({self.audience}, {self.duration_label})"

    def get_absolute_url(self) -> str:
        return reverse("workshop_detail", kwargs={"slug": self.slug})

    @property
    def audience_list(self) -> list:
        from .audience_data import split_slugs
        return split_slugs(self.audience)

    @property
    def level_list(self) -> list:
        from .audience_data import split_slugs
        return split_slugs(self.levels)

    @property
    def branch_list(self) -> list:
        from .audience_data import split_slugs
        return split_slugs(self.branches)

    @property
    def level_labels(self) -> list:
        from .audience_data import label_for
        return [label_for(s) for s in self.level_list]

    @property
    def branch_labels(self) -> list:
        from .audience_data import label_for
        return [label_for(s) for s in self.branch_list]

    @property
    def is_school(self) -> bool:
        return "school" in self.audience_list

    @property
    def audience_label(self) -> str:
        """'College', 'School' or 'College & School' (Task 19 multi-audience rows)."""
        a = self.audience_list
        if "college" in a and "school" in a:
            return "College & School"
        return "School" if "school" in a else "College"

    @property
    def audience_icon(self) -> str:
        return "fa-solid fa-school" if self.audience_list == ["school"] else "fa-solid fa-graduation-cap"

    @property
    def duration_label(self) -> str:
        m = int(self.duration_minutes or 0)
        if m >= 60 and m % 60 == 0:
            return "1 hour" if m == 60 else f"{m // 60} hours"
        return f"{m} min"

    THUMB_DIR = "mainapp/img/workshops"

    @property
    def thumb(self) -> dict | None:
        """Static thumbnail (Task 20): mainapp/img/workshops/<slug>.webp (1200×675)
        + <slug>-640.webp. None when the file isn't there, so templates fall back
        to the gradient + icon header."""
        from django.contrib.staticfiles import finders
        from django.templatetags.static import static

        large = f"{self.THUMB_DIR}/{self.slug}.webp"
        if not self.slug or not finders.find(large):
            return None
        small = f"{self.THUMB_DIR}/{self.slug}-640.webp"
        small_url = static(small) if finders.find(small) else static(large)
        return {"src": static(large), "src_sm": small_url, "path": large}

    @property
    def step_count(self) -> int:
        return sum(1 for m in (self.modules or []) if m.get("topics"))

    @property
    def mode_labels(self) -> list:
        return [str(m).replace("-", " ").capitalize() for m in (self.mode or [])]

    @property
    def batch_label(self) -> str:
        if self.batch_min and self.batch_max:
            return f"{self.batch_min}–{self.batch_max} students"
        if self.batch_max:
            return f"Up to {self.batch_max} students"
        return ""

    @property
    def teaching_minutes(self) -> int:
        return sum(int(m.get("duration_min") or 0) for m in (self.modules or []) if m.get("topics"))


class WorkshopProgram(models.Model):
    """
    Single settings row for the free community-initiative offer: the first
    `free_sessions_total` workshops are free. Edit `free_sessions_used` in the
    admin each time a free workshop is delivered (or booked).
    """

    free_sessions_total = models.PositiveIntegerField(default=20)
    free_sessions_used = models.PositiveIntegerField(default=0)
    offer_note = models.CharField(
        max_length=200, blank=True,
        default="Free — community initiative to teach students.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "workshop programme settings"
        verbose_name_plural = "workshop programme settings"

    def __str__(self) -> str:
        return f"Free workshops: {self.free_sessions_used} of {self.free_sessions_total} used"

    @classmethod
    def current(cls) -> "WorkshopProgram":
        obj = cls.objects.order_by("pk").first()
        if obj is None:
            from django.conf import settings
            obj = cls.objects.create(
                free_sessions_total=getattr(settings, "FREE_WORKSHOP_SLOTS_TOTAL", 20)
            )
        return obj

    @property
    def free_sessions_left(self) -> int:
        return max(0, int(self.free_sessions_total) - int(self.free_sessions_used))

    @property
    def is_free_open(self) -> bool:
        return self.free_sessions_left > 0

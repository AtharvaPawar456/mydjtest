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
    # Task 22 (IN-01) decision fields; blank = not shown.
    fee = models.CharField(max_length=80, blank=True, default="", help_text='e.g. "Free" or "₹1,500".')
    apply_by = models.DateField(null=True, blank=True)
    seats = models.PositiveSmallIntegerField(null=True, blank=True)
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
            "School projects only, comma-separated: working-model, craft-art, "
            "simple-electronics, coding-for-kids."
        ),
    )

    # --- Task 22: "menu card" detail fields. All optional; blank = derived default / hidden.
    OFFERING_GUIDE = "guide"
    OFFERING_KIT = "kit"
    OFFERING_CHOICES = [
        (OFFERING_GUIDE, "Guide only"),
        (OFFERING_KIT, "Kit + guide"),
    ]
    offering = models.CharField(
        max_length=8, choices=OFFERING_CHOICES, default=OFFERING_GUIDE,
        help_text="Guide only (default) or a ready kit is supplied with the guide.",
    )
    included = models.CharField(
        max_length=200, blank=True, default="",
        help_text=(
            "Comma-separated 'what's included' slugs: kit, source-code, circuit, report, ppt, "
            "video, support, viva-help. Blank = derived from the project's files."
        ),
    )
    abstract = models.TextField(blank=True, default="", help_text="3–4 line problem statement / summary.")
    applications = models.TextField(blank=True, default="", help_text="Real-world uses, one per line.")
    bom = models.TextField(
        blank=True, default="",
        help_text="Components table, one per line: qty | part | purpose | approx price | acc:<accessory id> (last two optional).",
    )
    circuit_diagram = models.TextField(blank=True, default="", help_text="Circuit diagram image URL.")
    in_use_photo = models.TextField(blank=True, default="", help_text="Photo of the build in hand / on a desk (URL).")
    simulation_url = models.URLField(max_length=500, blank=True, default="", help_text="Wokwi / Tinkercad simulation link.")
    viva_qa = models.TextField(
        blank=True, default="",
        help_text="Viva questions, one per line: Question? | Answer. Blank = category defaults.",
    )
    faq = models.TextField(
        blank=True, default="",
        help_text="Project FAQ, one per line: Question? | Answer. Blank = standard FAQ.",
    )
    price_note = models.CharField(
        max_length=160, blank=True, default="",
        help_text='Optional pricing line, e.g. "₹2,400 with kit · ₹600 guide only".',
    )
    build_type = models.CharField(
        max_length=12, blank=True, default="",
        choices=[("hardware", "Hardware"), ("software", "Software"), ("hybrid", "Hybrid"), ("simulation", "Simulation")],
        help_text="Blank = derived from category and tags.",
    )
    scale = models.CharField(
        max_length=8, blank=True, default="",
        choices=[("mini", "Mini project"), ("major", "Major / final-year project")],
        help_text="Blank = derived from levels (final-year → major).",
    )
    curriculum = models.CharField(
        max_length=200, blank=True, default="",
        help_text='School curriculum mapping, comma-separated, e.g. "CBSE Class 8 Science – Ch. 14".',
    )
    featured = models.BooleanField(default=False, help_text="Show in 'Featured this month' on the homepage.")
    updated_at = models.DateTimeField(auto_now=True, null=True)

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

    # --- Task 22 derived "menu card" facts (see menu_card.py)
    @property
    def technology_list(self) -> list:
        from . import menu_card
        return menu_card.technologies(self)

    @property
    def build_type_value(self) -> str:
        from . import menu_card
        return menu_card.build_type(self)

    @property
    def build_type_label(self) -> str:
        from . import menu_card
        return menu_card.BUILD_TYPE_LABELS.get(self.build_type_value, "")

    @property
    def scale_value(self) -> str:
        from . import menu_card
        return menu_card.scale(self)

    @property
    def scale_label(self) -> str:
        from . import menu_card
        return menu_card.SCALE_LABELS.get(self.scale_value, "")

    @property
    def price_value(self):
        from . import menu_card
        return menu_card.price_value(self)

    @property
    def price_label(self) -> str:
        from . import menu_card
        return menu_card.price_label(self)

    @property
    def offering_label(self) -> str:
        return "Kit + guide" if self.offering == self.OFFERING_KIT else "Guide only"

    @property
    def included_list(self) -> list:
        """[{'slug','label','icon'}] in display order."""
        from . import menu_card
        have = set(menu_card.included(self))
        return [{"slug": s, "label": l, "icon": i} for s, l, i in menu_card.INCLUDED_CHOICES if s in have]

    @property
    def build_hours(self):
        from . import menu_card
        return menu_card.parse_hours(self.est_time_hours)

    @property
    def build_time_label(self) -> str:
        return "" if self.est_time_hours in (None, "", "*") else str(self.est_time_hours)

    @property
    def application_list(self) -> list:
        from . import menu_card
        return menu_card.parse_lines(self.applications)

    @property
    def bom_rows(self) -> list:
        from . import menu_card
        return menu_card.parse_bom(self.bom)

    @property
    def faq_list(self) -> list:
        from . import menu_card
        return menu_card.parse_pairs(self.faq)

    @property
    def viva_list(self) -> list:
        from . import menu_card
        return menu_card.parse_pairs(self.viva_qa)

    @property
    def curriculum_list(self) -> list:
        return [c.strip() for c in (self.curriculum or "").split(",") if c.strip()]

    @property
    def last_updated(self):
        return self.updated_at or self.timestamp

    @property
    def ref(self) -> str:
        """Stable cross-table reference '<category>:<id>' (compare, shortlist, collections)."""
        return f"{self.category_slug}:{self.prodid}"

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
    STOCK_CHOICES = [("in-stock", "In stock"), ("on-order", "On order"), ("out", "Out of stock")]
    stock_status = models.CharField(max_length=10, choices=STOCK_CHOICES, default="on-order")
    ships_in_days = models.PositiveSmallIntegerField(default=3)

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
    featured = models.BooleanField(default=False, help_text="Show in 'Featured this month' on the homepage.")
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


# --------------------------------------------------------------------------
# Task 22: trust, sessions, site settings and content models.
# Every public block built on these hides itself when there is no real data.
# --------------------------------------------------------------------------

AUDIENCE_CHOICES = [("college", "College"), ("school", "School"), ("business", "Business"), ("other", "Other")]


class Testimonial(models.Model):
    """A real quote from a student, teacher or customer (TR-01). Never invent these."""
    name = models.CharField(max_length=80)
    role = models.CharField(max_length=120, blank=True, default="", help_text='e.g. "BE EXTC student" or "Science teacher".')
    institution = models.CharField(max_length=160, blank=True, default="")
    city = models.CharField(max_length=80, blank=True, default="")
    item_title = models.CharField(max_length=160, blank=True, default="", help_text="What they built / attended.")
    item_url = models.CharField(max_length=300, blank=True, default="")
    quote = models.TextField()
    photo_url = models.URLField(max_length=500, blank=True, default="")
    audience = models.CharField(max_length=10, choices=AUDIENCE_CHOICES, default="college")
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]

    def __str__(self):
        return f"{self.name} — {self.item_title or self.institution}"

    @property
    def byline(self) -> str:
        return " · ".join(p for p in (self.role, self.institution, self.city) if p)


class WorkshopSession(models.Model):
    """A delivered or scheduled workshop session (WS-06, HM-06, Event JSON-LD)."""
    workshop = models.ForeignKey(Workshop, null=True, blank=True, on_delete=models.SET_NULL, related_name="sessions")
    title = models.CharField(max_length=160, blank=True, default="", help_text="Blank = the workshop's title.")
    institution = models.CharField(max_length=160)
    city = models.CharField(max_length=80, blank=True, default="")
    date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    venue_address = models.CharField(max_length=300, blank=True, default="")
    photos = models.TextField(blank=True, default="", help_text="Semicolon-separated photo URLs.")
    attendees = models.PositiveIntegerField(null=True, blank=True)
    is_public = models.BooleanField(default=False, help_text="Open to the public (not just the host institution's students).")
    booking_url = models.URLField(max_length=500, blank=True, default="", help_text="Public booking/registration page. Required for Event markup.")
    show_institution = models.BooleanField(default=True, help_text="Untick if the institution hasn't agreed to be named.")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.date} | {self.display_title} @ {self.institution}"

    @property
    def display_title(self) -> str:
        return self.title or (self.workshop.title if self.workshop_id else "Workshop")

    @property
    def photo_list(self) -> list:
        return [u.strip() for u in (self.photos or "").split(";") if u.strip() and u.strip() != "*"]

    @property
    def is_upcoming(self) -> bool:
        from django.utils import timezone
        return self.date >= timezone.localdate()

    @property
    def is_event_eligible(self) -> bool:
        """Google Event rich results: public, dated, in-person, with a public booking page."""
        return bool(self.is_published and self.is_public and self.booking_url and self.is_upcoming
                    and (self.venue_address or self.city))


class SiteAnnouncement(models.Model):
    """Rotating top-bar message (GS-06)."""
    text = models.CharField(max_length=140)
    url = models.CharField(max_length=300, blank=True, default="")
    is_active = models.BooleanField(default=True)
    starts_on = models.DateField(null=True, blank=True)
    ends_on = models.DateField(null=True, blank=True)
    sort_order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ["sort_order", "pk"]

    def __str__(self):
        return self.text

    @classmethod
    def live(cls):
        from django.db.models import Q
        from django.utils import timezone
        today = timezone.localdate()
        return cls.objects.filter(is_active=True).filter(
            Q(starts_on__isnull=True) | Q(starts_on__lte=today)
        ).filter(Q(ends_on__isnull=True) | Q(ends_on__gte=today))


class SiteSettings(models.Model):
    """Single row of editable site-wide values (policy numbers, founder video, office hours)."""
    refund_policy = models.CharField(max_length=200, default="No refunds once work has started or a kit has been dispatched.")
    delivery_time = models.CharField(max_length=80, default="5–7 working days")
    support_days = models.PositiveSmallIntegerField(default=30)
    workshop_reschedule = models.CharField(max_length=200, default="A booked workshop can be rescheduled once, free of charge.")
    office_hours = models.CharField(max_length=120, default="Mon–Sat, 10 am – 7 pm IST")
    reply_time = models.CharField(max_length=80, default="usually within a few hours")
    founder_video_url = models.URLField(max_length=300, blank=True, default="", help_text="YouTube URL; the homepage block hides when blank.")
    founded_year = models.PositiveSmallIntegerField(default=2022)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "site settings"
        verbose_name_plural = "site settings"

    def __str__(self):
        return "Site settings"

    @classmethod
    def current(cls) -> "SiteSettings":
        """The saved row, or unsaved defaults (never writes on a page view)."""
        return cls.objects.order_by("pk").first() or cls()

    @property
    def support_label(self) -> str:
        return f"{self.support_days} days WhatsApp support"


class Guide(models.Model):
    """Short how-to article (CT-01). Body is trusted admin HTML."""
    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=160)
    summary = models.CharField(max_length=300)
    body = models.TextField(help_text="HTML (admin-only content).")
    audience = models.CharField(max_length=10, choices=AUDIENCE_CHOICES, default="college")
    reading_minutes = models.PositiveSmallIntegerField(default=5)
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("guide_detail", kwargs={"slug": self.slug})


class GlossaryTerm(models.Model):
    """One-line explanation of a technical term (CT-06)."""
    term = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True)
    short = models.CharField(max_length=300)
    detail = models.TextField(blank=True, default="")
    related_url = models.CharField(max_length=300, blank=True, default="")

    class Meta:
        ordering = ["term"]

    def __str__(self):
        return self.term


class Collection(models.Model):
    """Curated / rule-based project list (PL-07, PL-08, SE-05)."""
    KIND_CHOICES = [("curated", "Curated list"), ("year", "Academic-year titles")]
    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=160)
    intro = models.TextField(blank=True, default="")
    kind = models.CharField(max_length=8, choices=KIND_CHOICES, default="curated")
    # Rules (all optional, combined with AND)
    category = models.CharField(max_length=40, blank=True, default="", help_text="Category slug.")
    audience = models.CharField(max_length=10, blank=True, default="")
    level = models.CharField(max_length=40, blank=True, default="")
    branch = models.CharField(max_length=40, blank=True, default="")
    tag_contains = models.CharField(max_length=200, blank=True, default="", help_text="Comma-separated; any match in title/tags.")
    difficulty = models.CharField(max_length=16, blank=True, default="")
    max_price = models.PositiveIntegerField(null=True, blank=True, help_text="Rupees; projects with a numeric price ≤ this.")
    items = models.TextField(blank=True, default="", help_text="Explicit picks, one per line: <category>:<id>. Shown first.")
    limit = models.PositiveSmallIntegerField(default=12)
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("collection_detail", kwargs={"slug": self.slug})


class LearningPath(models.Model):
    """Ordered beginner → advanced journey across projects/workshops/guides (CT-05)."""
    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=160)
    intro = models.TextField(blank=True, default="")
    audience = models.CharField(max_length=10, choices=AUDIENCE_CHOICES, default="college")
    steps = models.TextField(help_text="One per line: Title | /url/ | short note")
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("learning_path_detail", kwargs={"slug": self.slug})

    @property
    def step_list(self) -> list:
        out = []
        for line in (self.steps or "").splitlines():
            parts = [p.strip() for p in line.split("|")]
            if parts and parts[0]:
                out.append({"title": parts[0], "url": parts[1] if len(parts) > 1 else "",
                            "note": parts[2] if len(parts) > 2 else ""})
        return out

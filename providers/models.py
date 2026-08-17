from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, default="scissors", help_text="Icon identifier or badge class")
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


class ProviderProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='provider_profile'
    )
    business_name = models.CharField(max_length=150)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='providers')
    tagline = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True, default="Main City")
    phone = models.CharField(max_length=30, blank=True, null=True)
    logo_url = models.URLField(blank=True, null=True)
    cover_image_url = models.URLField(blank=True, null=True)
    is_approved = models.BooleanField(default=True)
    is_suspended = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.business_name} ({self.category.name if self.category else 'General'})"

    @property
    def rating_summary(self):
        from reviews.models import Review
        reviews = Review.objects.filter(provider=self)
        if not reviews.exists():
            return {'avg': 0.0, 'count': 0}
        avg_rating = sum([r.rating for r in reviews]) / reviews.count()
        return {'avg': round(avg_rating, 1), 'count': reviews.count()}


class WorkingHours(models.Model):
    DAY_CHOICES = (
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    )
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='working_hours')
    day_of_week = models.IntegerField(choices=DAY_CHOICES)
    start_time = models.TimeField(default="09:00:00")
    end_time = models.TimeField(default="17:00:00")
    is_off = models.BooleanField(default=False)

    class Meta:
        unique_together = ('provider', 'day_of_week')
        ordering = ['day_of_week']

    def __str__(self):
        return f"{self.provider.business_name} - {self.get_day_of_week_display()}"


class BlockedDate(models.Model):
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='blocked_dates')
    date = models.DateField()
    reason = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        unique_together = ('provider', 'date')
        ordering = ['date']

    def __str__(self):
        return f"{self.provider.business_name} blocked on {self.date}"


class ProviderPhoto(models.Model):
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='gallery_photos')
    image_url = models.URLField()
    caption = models.CharField(max_length=150, blank=True, null=True)

    def __str__(self):
        return f"Photo for {self.provider.business_name}"

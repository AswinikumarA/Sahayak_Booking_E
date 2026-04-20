from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100)
    image_data = models.BinaryField(blank=True, null=True)
    image_name = models.CharField(max_length=255, blank=True)
    image_type = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dashboard_category'  # Use existing table name
        managed = False  # Don't create/alter table, just read

    def __str__(self):
        return self.name

    @property
    def image_base64(self):
        if self.image_data:
            import base64
            encoded = base64.b64encode(self.image_data).decode('utf-8')
            return f"data:{self.image_type};base64,{encoded}"
        return None

class SubCategory(models.Model):
    category = models.ForeignKey(
        Category, 
        on_delete=models.CASCADE, 
        related_name='sub_categories'
    )
    name = models.CharField(max_length=100)
    image_data = models.BinaryField(blank=True, null=True)
    image_name = models.CharField(max_length=255, blank=True)
    image_type = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def image_base64(self):
        if self.image_data:
            import base64
            encoded = base64.b64encode(self.image_data).decode('utf-8')
            return f"data:{self.image_type};base64,{encoded}"
        return None

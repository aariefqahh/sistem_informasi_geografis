from django.db import models

# Create your models here.
class mahasiswa(models.Model):
    nama = models.CharField(max_length=100)
    nim = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.nama} - {self.nim}"

from django.db import models

class Desa(models.Model):
    nama = models.CharField(max_length=100)

    def __str__(self):
        return self.nama


from django.db import models


class Geometri(models.Model):

    JENIS = (
        ("Point","Point"),
        ("Polygon","Polygon"),
        ("Polyline","Polyline"),
    )

    nama = models.CharField(max_length=100)

    jenis = models.CharField(max_length=20,choices=JENIS)

    geometry = models.JSONField()

    dibuat = models.DateTimeField(auto_now_add=True)  # otomatis terisi saat create

    luas = models.FloatField(null=True, blank=True)      # hanya untuk Polygon
    panjang = models.FloatField(null=True, blank=True)  # hanya untuk Polyline
    warna = models.CharField(max_length=20, default="#3388ff")  # warna default

    def __str__(self):
        return f"{self.nama} ({self.jenis})"
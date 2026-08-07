from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
import json, math
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import GeometriSerializer
from .models import Geometri
from django.db.models import Q

# =========================
# INPUT DATA
# =========================

def input_data(request):

    if request.method == "POST":

        nama = request.POST["nama"]
        jenis = request.POST["jenis"]
        geometry_str = request.POST.get("geometry")

        warna = request.POST.get("warna", "#3388ff")
        
        geometry = json.loads(geometry_str)
        luas = None
        panjang = None

        if jenis == "Polygon" and geometry.get("type") == "Polygon":
            luas = hitung_luas_polygon(geometry["coordinates"])
        elif jenis == "Polyline" and geometry.get("type") == "LineString":
            panjang = hitung_panjang_linestring(geometry["coordinates"])
        

        Geometri.objects.create(
            nama=nama,
            jenis=jenis,
            geometry=geometry,
            warna=warna,
            luas=luas,
            panjang=panjang,
        )

        return redirect("input")

    data = Geometri.objects.all()

    return render(
        request,
        "input.html",
        {
            "data": data
        }
    )


# =========================
# EDIT DATA
# =========================

def edit_data(request, id):
    data = get_object_or_404(Geometri, id=id)
    
    if request.method == "POST":
        data.nama = request.POST["nama"]
        data.jenis = request.POST["jenis"]
        # Update geometry juga
        data.geometry = json.loads(request.POST["geometry"])
        data.save()
        return redirect("input")
    
    return render(
        request,
        "edit.html",
        {
            "data": data,
            "geometry": json.dumps(data.geometry)
        }
    )

# =========================
# HAPUS DATA
# =========================

def hapus_data(request):
    if request.method == "POST":
        ids = request.POST.getlist("delete_checkbox")  # Ambil semua checkbox yang dicentang
        Geometri.objects.filter(id__in=ids).delete()
        return redirect("input_data")
    
    return redirect("input_data")


# =========================
# HALAMAN PETA
# =========================

def map(request):

    nama_lokasi = Geometri.objects.values_list(
        "nama",
        flat=True
    ).distinct()

    return render(
        request,
        "map.html",
        {
            "nama_lokasi": nama_lokasi
        }
    )




def update_warna(request):
    if request.method == "POST":
        id_obj = request.POST.get("id")
        warna_baru = request.POST.get("warna")
        
        print(f"Update warna - ID: {id_obj}, Warna: {warna_baru}")  # Debug
        
        try:
            obj = Geometri.objects.get(id=id_obj)
            obj.warna = warna_baru
            obj.save()
            print(f"✅ Berhasil update: {obj.nama}")  # Debug
            return JsonResponse({"success": True})
        except Geometri.DoesNotExist:
            print(f"❌ Data tidak ditemukan: {id_obj}")  # Debug
            return JsonResponse({"success": False, "error": "Data tidak ditemukan"})
        except Exception as e:
            print(f"❌ Error: {str(e)}")  # Debug
            return JsonResponse({"success": False, "error": str(e)})
    
    return JsonResponse({"success": False, "error": "Method tidak valid"})


def hitung_luas_polygon(coordinates):
    coords = coordinates[0]
    area = 0.0
    n = len(coords)
    for i in range(n):
        j = (i + 1) % n
        area += coords[i][0] * coords[j][1]
        area -= coords[j][0] * coords[i][1]
    area = abs(area) / 2.0
    area_m2 = area * (111320 ** 2)
    return area_m2


def hitung_panjang_linestring(coordinates):
    def haversine(lon1, lat1, lon2, lat2):
        R = 6371000
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)
        a = math.sin(delta_phi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        return R * c
    
    total = 0.0
    for i in range(len(coordinates) - 1):
        lon1, lat1 = coordinates[i]
        lon2, lat2 = coordinates[i+1]
        total += haversine(lon1, lat1, lon2, lat2)
    return total
# =========================
# DATA GEOJSON
# =========================

def data_peta(request):
    nama = request.GET.get("nama", "")
    jenis = request.GET.getlist("jenis")
    
    query = Q()
    if nama:
        query &= Q(nama=nama)
    if jenis:
        query |= Q(jenis__in=jenis)
    
    data = Geometri.objects.filter(query)
    
    features = []
    for d in data:
        feature = {
            "type": "Feature",
            "properties": {
                "nama": d.nama,
                "jenis": d.jenis,
                "warna": d.warna,
                "luas": d.luas,  # ✅ Ini sudah ada
                "panjang": d.panjang,
                "id": d.id,
            },
            "geometry": d.geometry
        }
        features.append(feature)
    
    return JsonResponse({
        "type": "FeatureCollection",
        "features": features
    })
# views.py

@api_view(['GET', 'POST'])
def api_geometri_list(request):
    """
    GET: Tampilkan semua data
    POST: Buat data baru
    """
    if request.method == 'GET':
        geometri = Geometri.objects.all()
        serializer = GeometriSerializer(geometri, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = GeometriSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
def api_geometri_detail(request, pk):
    """
    GET: Tampilkan data by ID
    PUT: Update data
    DELETE: Hapus data
    """
    try:
        geometri = Geometri.objects.get(pk=pk)
    except Geometri.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = GeometriSerializer(geometri)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = GeometriSerializer(geometri, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        geometri.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
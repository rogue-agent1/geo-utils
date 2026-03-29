#!/usr/bin/env python3
"""geo_utils - Haversine, bearing, midpoint, bounding box, geofence."""
import sys, argparse, math, json

R = 6371.0  # Earth radius km

def haversine(lat1, lon1, lat2, lon2):
    la1, lo1, la2, lo2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat, dlon = la2-la1, lo2-lo1
    a = math.sin(dlat/2)**2 + math.cos(la1)*math.cos(la2)*math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

def bearing(lat1, lon1, lat2, lon2):
    la1, lo1, la2, lo2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlon = lo2 - lo1
    x = math.sin(dlon)*math.cos(la2)
    y = math.cos(la1)*math.sin(la2) - math.sin(la1)*math.cos(la2)*math.cos(dlon)
    return (math.degrees(math.atan2(x, y)) + 360) % 360

def midpoint(lat1, lon1, lat2, lon2):
    la1, lo1, la2, lo2 = map(math.radians, [lat1, lon1, lat2, lon2])
    bx = math.cos(la2)*math.cos(lo2-lo1)
    by = math.cos(la2)*math.sin(lo2-lo1)
    lat = math.atan2(math.sin(la1)+math.sin(la2), math.sqrt((math.cos(la1)+bx)**2+by**2))
    lon = lo1 + math.atan2(by, math.cos(la1)+bx)
    return math.degrees(lat), math.degrees(lon)

def destination(lat, lon, bearing_deg, dist_km):
    la, lo, br = math.radians(lat), math.radians(lon), math.radians(bearing_deg)
    d = dist_km / R
    lat2 = math.asin(math.sin(la)*math.cos(d)+math.cos(la)*math.sin(d)*math.cos(br))
    lon2 = lo + math.atan2(math.sin(br)*math.sin(d)*math.cos(la), math.cos(d)-math.sin(la)*math.sin(lat2))
    return math.degrees(lat2), math.degrees(lon2)

def bounding_box(lat, lon, radius_km):
    dlat = math.degrees(radius_km / R)
    dlon = math.degrees(radius_km / (R * math.cos(math.radians(lat))))
    return {"min_lat": lat-dlat, "max_lat": lat+dlat, "min_lon": lon-dlon, "max_lon": lon+dlon}

def in_geofence(lat, lon, fence_lat, fence_lon, radius_km):
    return haversine(lat, lon, fence_lat, fence_lon) <= radius_km

def main():
    p = argparse.ArgumentParser(description="Geographic utilities")
    sub = p.add_subparsers(dest="cmd")
    d = sub.add_parser("distance"); d.add_argument("lat1",type=float); d.add_argument("lon1",type=float)
    d.add_argument("lat2",type=float); d.add_argument("lon2",type=float)
    sub.add_parser("demo")
    args = p.parse_args()
    if args.cmd == "distance":
        km = haversine(args.lat1, args.lon1, args.lat2, args.lon2)
        b = bearing(args.lat1, args.lon1, args.lat2, args.lon2)
        print(f"{km:.2f} km, bearing {b:.1f}°")
    elif args.cmd == "demo":
        sf = (37.7749, -122.4194); ny = (40.7128, -74.0060); london = (51.5074, -0.1278)
        print(f"SF → NY: {haversine(*sf,*ny):.1f} km, bearing {bearing(*sf,*ny):.1f}°")
        print(f"SF → London: {haversine(*sf,*london):.1f} km")
        mid = midpoint(*sf, *ny)
        print(f"Midpoint SF-NY: ({mid[0]:.4f}, {mid[1]:.4f})")
        dest = destination(*sf, 90, 100)
        print(f"100km east of SF: ({dest[0]:.4f}, {dest[1]:.4f})")
        bb = bounding_box(*sf, 10)
        print(f"10km bbox around SF: {json.dumps({k:round(v,4) for k,v in bb.items()})}")
        print(f"Oakland in 50km fence of SF: {in_geofence(37.8044, -122.2712, *sf, 50)}")
    else: p.print_help()
if __name__ == "__main__": main()

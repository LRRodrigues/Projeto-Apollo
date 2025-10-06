# Módulo de Inteligência de Alvo
import geoip2.database, socket, asyncio, os
ip_cache = {}
GEO_DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'GeoLite2-Country.mmdb')
try:
    geoip_reader = geoip2.database.Reader(GEO_DB_PATH)
except FileNotFoundError:
    print(f"[!] AVISO: Mapa estelar (GeoLite2) não encontrado. Geolocalização desativada.")
    geoip_reader = None
async def get_enriched_data(ip: str):
    if ip in ip_cache: return ip_cache[ip]
    enriched_info = {"country_code": "N/A", "hostname": "N/A"}
    if geoip_reader:
        try:
            response = geoip_reader.country(ip)
            if response.country.iso_code: enriched_info["country_code"] = response.country.iso_code
        except geoip2.errors.AddressNotFoundError: pass
    try:
        loop = asyncio.get_running_loop()
        res = await loop.run_in_executor(None, socket.gethostbyaddr, ip)
        enriched_info["hostname"] = res[0]
    except (socket.herror, socket.gaierror): pass
    ip_cache[ip] = enriched_info
    return enriched_info

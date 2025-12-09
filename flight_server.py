from mcp.server.fastmcp import FastMCP
import os
import json
from datetime import datetime
app = FastMCP(name="flightinfo")
# Chemin absolu vers le dossier resources
FLIGHTS_PATH = os.path.join(os.path.dirname(__file__), "flights.json")
def _load_flights():
    with open(FLIGHTS_PATH, "r", encoding="utf-8") as f:

        return json.load(f).get("flights", [])
@app.resource("flights://today")
def flights_resource():
    """Resource qui expose la liste des vols du jour.L'URL 'flights://today' sera visible par Copilot/Claude.
    """
    with open(FLIGHTS_PATH, "r", encoding="utf-8") as f:
        return f.read()
@app.tool()
def find_flight(flight_number: str) -> str:
    """Trouve un vol par son numéro (ex: AF1234)"""
    flights = _load_flights()
    for flight in flights:
        if flight.get("flight_number", "").upper() == flight_number.upper():
            return f"""✈️ Vol {flight["flight_number"]} ({flight["airline"]})
            {flight["departure_city"]} → {flight["arrival_city"]}
            Départ : {flight["departure_time"]} | Arrivée :
                {flight["arrival_time"]}
            Statut : {flight["status"]}"""
        return f"Vol {flight_number} non trouvé aujourd'hui."
@app.tool()
def flights_to(destination: str) -> str:
    """Liste tous les vols à destination d'une ville aujourd'hui."""
    flights = _load_flights()
    matches = [f for f in flights if destination.lower() in
    f["arrival_city"].lower()]
    if not matches:
        return f"Aucun vol trouvé vers {destination.title()} aujourd'hui."
    
    result = f"Vols vers {destination.title()} ({len(matches)}trouvé(s)) :\n\n"
    for f in matches:
        result += f"• {f['flight_number']} ({f['airline']}) →{f['arrival_city']} à {f['arrival_time']} – {f['status']}\n"
    return result.strip()

@app.tool()
def flights_by_status(status: str) -> str:
    """Renvoie tous les vols ayant un statut particulier.
    
    Statuts possibles : 
    - À l'heure / On Time
    - Retardé / Delayed
    - Annulé / Cancelled
    - Embarquement / Boarding
    - Atterri / Landed
    """
    flights = _load_flights()
    
    # Normaliser le statut pour la recherche
    status_lower = status.lower()
    matches = [f for f in flights if status_lower in f.get("status", "").lower()]
    
    if not matches:
        return f"Aucun vol avec le statut '{status}' aujourd'hui."
    
    # Grouper par statut exact pour un affichage plus précis
    result = f" Vols avec statut '{status}' ({len(matches)} trouvé(s)) :\n\n"
    
    for flight in matches:
        emoji = {
            "à l'heure": "✅",
            "on time": "✅",
            "retardé": "⏰",
            "delayed": "⏰",
            "annulé": "❌",
            "cancelled": "❌",
            "embarquement": "🛫",
            "boarding": "🛫",
            "atterri": "🛬",
            "landed": "🛬"
        }.get(flight["status"].lower(), "🔹")
        
        result += f"{emoji} {flight['flight_number']} ({flight['airline']})\n"
        result += f"   {flight['departure_city']} → {flight['arrival_city']}\n"
        result += f"   Départ: {flight['departure_time']} | Arrivée: {flight['arrival_time']}\n"
        result += f"   Statut: {flight['status']}\n\n"
    
    return result.strip()

@app.tool()
def analyze_flight_operations(include_recommendations: bool = True) -> str:
    """Analyse intelligente des opérations aériennes du jour avec recommandations.
    
    Cette tool implémente une logique métier qui :
    - Calcule les statistiques de ponctualité par compagnie
    - Identifie les routes problématiques
    - Détecte les patterns de retard
    - Génère des recommandations opérationnelles
    
    Args:
        include_recommendations: Inclure les recommandations d'action (défaut: True)
    """
    flights = _load_flights()
    
    if not flights:
        return "Aucune donnée de vol disponible pour l'analyse."
    
    # === STATISTIQUES GLOBALES ===
    total_flights = len(flights)
    status_counts = {}
    airline_stats = {}
    route_issues = {}
    
    for flight in flights:
        status = flight.get("status", "Inconnu")
        airline = flight.get("airline", "Inconnu")
        route = f"{flight.get('departure_city')} → {flight.get('arrival_city')}"
        
        # Compter les statuts
        status_counts[status] = status_counts.get(status, 0) + 1
        
        # Stats par compagnie
        if airline not in airline_stats:
            airline_stats[airline] = {"total": 0, "delayed": 0, "cancelled": 0, "on_time": 0}
        airline_stats[airline]["total"] += 1
        
        if "retardé" in status.lower() or "delayed" in status.lower():
            airline_stats[airline]["delayed"] += 1
            route_issues[route] = route_issues.get(route, 0) + 1
        elif "annulé" in status.lower() or "cancelled" in status.lower():
            airline_stats[airline]["cancelled"] += 1
            route_issues[route] = route_issues.get(route, 0) + 1
        elif "l'heure" in status.lower() or "on time" in status.lower():
            airline_stats[airline]["on_time"] += 1
    
    # Calculer les taux de ponctualité
    for airline, stats in airline_stats.items():
        if stats["total"] > 0:
            stats["punctuality_rate"] = round((stats["on_time"] / stats["total"]) * 100, 1)
            stats["problem_rate"] = round(((stats["delayed"] + stats["cancelled"]) / stats["total"]) * 100, 1)
    
    # === GÉNÉRATION DU RAPPORT ===
    result = " ANALYSE DES OPÉRATIONS AÉRIENNES\n"
    result += "=" * 50 + "\n\n"
    
    # 1. Vue d'ensemble
    result += f" STATISTIQUES GLOBALES\n"
    result += f"Total des vols : {total_flights}\n\n"
    
    result += "Répartition par statut :\n"
    for status, count in sorted(status_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = round((count / total_flights) * 100, 1)
        emoji = {
            "À l'heure": "✅", "On Time": "✅",
            "Retardé": "⏰", "Delayed": "⏰",
            "Annulé": "❌", "Cancelled": "❌",
            "Embarquement": "🛫", "Boarding": "🛫",
            "Atterri": "🛬", "Landed": "🛬"
        }.get(status, "🔹")
        result += f"  {emoji} {status}: {count} ({percentage}%)\n"
    
    # 2. Performance par compagnie
    result += f"\n PERFORMANCE PAR COMPAGNIE\n"
    sorted_airlines = sorted(airline_stats.items(), 
                            key=lambda x: x[1]["punctuality_rate"], 
                            reverse=True)
    
    for airline, stats in sorted_airlines:
        result += f"\n{airline}:\n"
        result += f"  • Vols totaux: {stats['total']}\n"
        result += f"  • À l'heure: {stats['on_time']} ({stats['punctuality_rate']}%)\n"
        result += f"  • Retardés: {stats['delayed']}\n"
        result += f"  • Annulés: {stats['cancelled']}\n"
        result += f"  • Taux de problèmes: {stats['problem_rate']}%\n"
    
    # 3. Routes problématiques
    if route_issues:
        result += f"\n ROUTES AVEC INCIDENTS\n"
        sorted_routes = sorted(route_issues.items(), key=lambda x: x[1], reverse=True)
        for route, issues in sorted_routes[:5]:  # Top 5
            result += f"  • {route}: {issues} incident(s)\n"
    
    # 4. Recommandations
    if include_recommendations:
        result += f"\n RECOMMANDATIONS OPÉRATIONNELLES\n"
        
        # Analyser les problèmes
        total_delayed = sum(stats["delayed"] for stats in airline_stats.values())
        total_cancelled = sum(stats["cancelled"] for stats in airline_stats.values())
        delay_rate = round((total_delayed / total_flights) * 100, 1)
        
        if delay_rate > 20:
            result += "\n NIVEAU D'ALERTE: ÉLEVÉ\n"
            result += "  • Taux de retard critique détecté\n"
            result += "  • Actions immédiates:\n"
            result += "    - Renforcer la coordination avec le contrôle aérien\n"
            result += "    - Alerter les équipes au sol\n"
            result += "    - Préparer des communications passagers\n"
        elif delay_rate > 10:
            result += "\n NIVEAU D'ALERTE: MODÉRÉ\n"
            result += "  • Surveillance accrue recommandée\n"
            result += "  • Anticiper les besoins en rebooking\n"
        else:
            result += "\n✅ NIVEAU D'ALERTE: NORMAL\n"
            result += "  • Opérations dans les normes\n"
        
        # Recommandations spécifiques par compagnie
        for airline, stats in sorted_airlines:
            if stats["problem_rate"] > 30:
                result += f"\n {airline}: Problèmes significatifs détectés\n"
                result += f"   → Investigation requise sur les causes\n"
                result += f"   → Contact recommandé avec les opérations de la compagnie\n"
        
        # Recommandations pour les routes
        if route_issues:
            worst_route = max(route_issues.items(), key=lambda x: x[1])
            result += f"\n  Route la plus impactée: {worst_route[0]}\n"
            result += f"   → Vérifier les conditions météo sur cette route\n"
            result += f"   → Envisager des routages alternatifs\n"
    
    result += "\n" + "=" * 50 + "\n"
    result += f" Analyse générée le {datetime.now().strftime('%Y-%m-%d à %H:%M')}\n"
    
    return result

if __name__ == "__main__":
    app.run(transport="stdio")
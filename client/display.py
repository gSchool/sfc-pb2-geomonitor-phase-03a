"""Functions for formatting earthquake data for terminal display."""

from collections import Counter


def format_earthquake(quake):
    """Format a single earthquake as a human-readable string.

    Args:
        quake: A parsed earthquake dict.

    Returns:
        A formatted string like:
        "M 6.2   |  45km NNE of Hualien City, Taiwan  |  2024-04-03 00:58 UTC"
    """
    mag = quake.get("magnitude", 0.0)
    place = quake.get("place", "Unknown")
    time = quake.get("time", "Unknown")
    return f"M {mag:<5} |  {place}  |  {time}"


def format_significant_earthquake(quake):
    """Format a significant earthquake with extra detail fields.

    Includes felt reports, tsunami warnings, and alert level when available.

    Args:
        quake: A parsed earthquake dict (should include felt, tsunami, alert).

    Returns:
        A multi-line formatted string with additional details.
    """
    base = format_earthquake(quake)
    felt = quake.get("felt")
    tsunami = quake.get("tsunami", 0)
    alert = quake.get("alert")

    extras = []
    if felt is not None:
        extras.append(f"Felt by {felt:,}")
    if tsunami:
        extras.append("TSUNAMI WARNING")
    if alert:
        extras.append(f"Alert: {alert.upper()}")

    if extras:
        return f"{base}\n{'':>8}{' | '.join(extras)}"
    return base


def display_earthquakes(quakes, formatter=None):
    """Print a formatted list of earthquakes to the terminal.

    Args:
        quakes: List of parsed earthquake dicts.
        formatter: Optional formatting function (defaults to format_earthquake).
    """
    if formatter is None:
        formatter = format_earthquake

    if not quakes:
        print("\nNo earthquakes found matching your criteria.")
        return

    print(f"\n{len(quakes)} earthquake(s) found:\n")
    print("-" * 72)
    for quake in quakes:
        print(formatter(quake))
    print("-" * 72)


def display_summary(quakes):
    """Print summary statistics about a list of earthquakes.

    Args:
        quakes: List of parsed earthquake dicts.
    """
    if not quakes:
        return

    magnitudes = [q.get("magnitude", 0) for q in quakes]
    avg_mag = sum(magnitudes) / len(magnitudes)
    max_mag = max(magnitudes)

    skip_words = {
        "of", "the", "km", "N", "S", "E", "W", "NE", "NW", "SE", "SW",
        "NNE", "NNW", "SSE", "SSW", "ENE", "WNW", "ESE", "WSW",
    }
    region_words = []
    for quake in quakes:
        for word in quake.get("place", "").split():
            cleaned = word.strip(",.")
            if cleaned not in skip_words and not cleaned.isdigit():
                region_words.append(cleaned)

    most_common = Counter(region_words).most_common(1)
    top_region = most_common[0][0] if most_common else "N/A"

    print(f"\nSummary:")
    print(f"  Total:              {len(quakes)} earthquakes")
    print(f"  Strongest:          M {max_mag}")
    print(f"  Average magnitude:  M {avg_mag:.1f}")
    print(f"  Most mentioned:     {top_region}")

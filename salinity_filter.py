from sea import Sea, SeaError


def filter_by_salinity(seas, min_salinity, max_salinity):
    Sea.validate_number(min_salinity, "Минимальная солёность")
    Sea.validate_number(max_salinity, "Максимальная солёность")
    if min_salinity > max_salinity:
        raise SeaError("Минимальная солёность не может быть больше максимальной")
    return [sea for sea in seas if min_salinity <= sea.salinity <= max_salinity]

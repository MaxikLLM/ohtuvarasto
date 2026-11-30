import math

from flask import Flask, render_template, request

from varasto import Varasto


def _render_locations(locations, message=None, error=None, status=200):
    return (
        render_template(
            "index.html",
            locations=locations,
            message=message,
            error=error,
        ),
        status,
    )


def _parse_amount(field_name):
    try:
        amount = float(request.form[field_name])
    except (KeyError, ValueError):
        return None
    if not math.isfinite(amount) or amount < 0:
        return None
    return amount


def _find_location(locations, location_id):
    return next(
        (item for item in locations if item["id"] == location_id), None
    )


def _register_index_route(application, locations):
    @application.get("/")
    def index():
        return _render_locations(locations)


def _register_create_route(application, locations):
    next_location_id = 1

    @application.post("/locations")
    def create_location():
        nonlocal next_location_id
        name = request.form.get("name", "").strip()
        capacity = _parse_amount("capacity")
        if not name or capacity is None:
            return _render_locations(
                locations,
                error="Enter a name and a valid non-negative capacity.",
                status=400,
            )

        locations.append(
            {
                "id": next_location_id,
                "name": name,
                "storage": Varasto(capacity),
            }
        )
        next_location_id += 1
        return _render_locations(
            locations, message=f"Location “{name}” created."
        )


def _register_add_route(application, locations):
    @application.post("/locations/<int:location_id>/add")
    def add_stock(location_id):
        location = _find_location(locations, location_id)
        amount = _parse_amount("amount")
        if location is None:
            return _render_locations(
                locations, error="Location not found.", status=404
            )
        if amount is None:
            return _render_locations(
                locations,
                error="Enter a valid non-negative amount.", status=400
            )

        location["storage"].lisaa_varastoon(amount)
        return _render_locations(
            locations, message=f"Added {amount:g} units."
        )


def _register_remove_route(application, locations):
    @application.post("/locations/<int:location_id>/remove")
    def remove_stock(location_id):
        location = _find_location(locations, location_id)
        amount = _parse_amount("amount")
        if location is None:
            return _render_locations(
                locations, error="Location not found.", status=404
            )
        if amount is None:
            return _render_locations(
                locations,
                error="Enter a valid non-negative amount.", status=400
            )

        removed = location["storage"].ota_varastosta(amount)
        return _render_locations(
            locations, message=f"Removed {removed:g} units."
        )


def _register_delete_route(application, locations):
    @application.post("/locations/<int:location_id>/delete")
    def delete_location(location_id):
        location = _find_location(locations, location_id)
        if location is None:
            return _render_locations(
                locations, error="Location not found.", status=404
            )

        locations.remove(location)
        return _render_locations(
            locations, message=f"Location “{location['name']}” deleted."
        )


def create_app():
    application = Flask(__name__)
    locations = []
    _register_index_route(application, locations)
    _register_create_route(application, locations)
    _register_add_route(application, locations)
    _register_remove_route(application, locations)
    _register_delete_route(application, locations)
    return application


app = create_app()


if __name__ == "__main__":
    app.run()

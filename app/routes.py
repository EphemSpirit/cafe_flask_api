from flask import jsonify, render_template, request
from sqlalchemy import exc
from sqlalchemy.sql.expression import func
from app.models.cafe import Cafe
from app.extensions import db
import os

def register_routes(app):
    @app.get("/")
    def home():
        return render_template("index.html")

    @app.get("/random")
    def random():
        cafe = db.session.execute(db.select(Cafe).order_by(func.random()).limit(1)).scalar()
        return jsonify(cafe=cafe.to_dict()), 200


    @app.get("/all")
    def all_cafes():
        cafes = db.session.execute(db.select(Cafe)).scalars()
        cafe_dicts = [cafe.to_dict() for cafe in cafes]
        return jsonify(cafe_dicts), 200


    # HTTP GET - Read Record
    @app.get("/search")
    def search():
        location = request.args.get("loc")
        cafes = db.session.execute(db.select(Cafe).where(Cafe.location == location)).scalars().all()
        if cafes:
            cafe_dicts = [cafe.to_dict() for cafe in cafes]
            return jsonify(cafe_dicts), 200
        else:
            error_dict = {
                "error": {
                    "Not Found": "Sorry, we don't have a cafe at that location"
                }
            }
            return jsonify(error_dict), 404

    # HTTP POST - Create Record
    @app.post("/add")
    def create():
        try:
            cafe = Cafe(
                name=request.form.get("name"),
                map_url=request.form.get("map_url"),
                img_url=request.form.get("img_url"),
                location=request.form.get("location"),
                seats=request.form.get("seats"),
                has_toilet=bool(request.form.get("has_toilets")),
                has_wifi=bool(request.form.get("has_wifi")),
                has_sockets=bool(request.form.get("has_sockets")),
                can_take_calls=bool(request.form.get("can_take_calls")),
                coffee_price=request.form.get("coffee_price")
            )
            db.session.add(cafe)
            db.session.commit()
            return jsonify({
                "response": {
                    "success": "Successfully added the new cafe"
                }
            }), 201
        except (exc.StatementError, exc.IntegrityError):
            return  jsonify({
                "response": {
                    "error": "There was an error creating the cafe"
                }
            }), 404

    # HTTP PUT/PATCH - Update Record
    @app.patch("/update-price/<int:id>")
    def update_price(id):
        try:
            cafe = db.get(Cafe, id)
            cafe.coffee_price = request.args.get("coffee_price")
            db.session.commit()
            return jsonify(response={"success": "Successfully updated the price."}), 200
        except AttributeError:
            return jsonify(error={"Not Found": "Sorry, no cafe with that id was found in the database"}), 404

    # HTTP DELETE - Delete Record
    @app.delete("/report-closed/<int:id>")
    def delete(id):
        if request.args.get("api-key") == os.getenv("API_KEY"):
            try:
                cafe = db.get(Cafe, id)
            except AttributeError:
                return jsonify({"error": {"Not Found": "Sorry, a cafe with that id was not found in the database"}}), 404
            else:
                db.session.delete(cafe)
                db.session.commit()
                return jsonify(response={"success": "Cafe successfully deleted"}), 200
        else:
            return jsonify(response={"error": "Sorry, that's not allowed. Make sure you have the correct api_key"})

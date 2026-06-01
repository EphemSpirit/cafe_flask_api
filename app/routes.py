from flask import jsonify, render_template, request
from sqlalchemy import exc
from sqlalchemy.sql.expression import func
from app.models.cafe import Cafe
from app.extensions import db

def register_routes(app):
    @app.get("/")
    def home():
        return render_template("index.html")

    @app.get("/random")
    def random():
        cafe = db.session.execute(db.select(Cafe).order_by(func.random()).limit(1)).scalar()
        return jsonify(cafe=cafe.to_dict())


    @app.get("/all")
    def all_cafes():
        cafes = db.session.execute(db.select(Cafe)).scalars()
        cafe_dicts = [cafe.to_dict() for cafe in cafes]
        return jsonify(cafe_dicts)


    # HTTP GET - Read Record
    @app.get("/search")
    def search():
        location = request.args.get("loc")
        cafes = db.session.execute(db.select(Cafe).where(Cafe.location == location)).scalars().all()
        if cafes:
            cafe_dicts = [cafe.to_dict() for cafe in cafes]
            return jsonify(cafe_dicts)
        else:
            error_dict = {
                "error": {
                    "Not Found": "Sorry, we don't have a cafe at that location"
                }
            }
            return jsonify(error_dict)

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
            })
        except exc.StatementError, exc.IntegrityError:
            return  jsonify({
                "response": {
                    "error": "There was an error creating the cafe"
                }
            })

    # HTTP PUT/PATCH - Update Record

    # HTTP DELETE - Delete Record
from flask import Flask, jsonify,request, Response,Blueprint
import requests
from models.note import Note
from configuration.dbconfiguration import db
from sqlalchemy.exc import SQLAlchemyError
from services.markdown_service import convert_to_markdown
from services.grammar import check_grammar
notes_bp = Blueprint("note",__name__)


@notes_bp.route("/notes", methods=['POST'])
def addNotes():
    try:
        response = request.get_json()
        if not response:
            return jsonify({
                "error":"Request body is required"
            }),400
        
        title = response.title,
        content = response.content

        if not title or not content:
            return jsonify({
                "error": "Title and content are required"
            }),400
    

        note = Note(
        
            title = response.title,
            content = response.content
        )

        db.session.add(note)
        db.session.commit()

        return jsonify({
            "message": "Note saved successfully",
            "id": note.id,
            "title": note.title,
            "content": note.content
        }),201
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({
            "error": "Database operation failed",
            "details": str(e)
        }),500
    except Exception as e:
        db.session.rollback()
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }),500




@notes_bp.route("/notes/upload", methods=['POST'])
def uploadfile():

    try: 
        file = request.files.get("files")
        if not file:
                  return jsonify({
                      "error": "File is required"
                  }),400
        content = file.read().decode("utf-8")
        corrected_content, suggestions = check_grammar(content)

        

        if not file.filename.lower().endswith(".md"):
            return jsonify({
                "error":"Only markdown files are allowed"
            }),400

        title = file.filename.rsplit(".",1)[0]

        

        if not content.strip():
            return jsonify({
                "error": "File cannot be empty"
            }),400

        note = Note(
            title=title,
            content=content,
            corrected_content=corrected_content
        )

        db.session.add(note)
        db.session.commit()

        return jsonify({
        "message": "Note saved successfully",
        "id": note.id,
        "original_content": note.content,
        "corrected_content": note.corrected_content,
        "grammar_suggestions": suggestions
        }), 201

    except UnicodeDecodeError:
        return jsonify({
            "error": "File must contain valid utf-8 test"
        }),400

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "error":"Database operation failed"
        }),500

   

@notes_bp.route("/notes/<int:id>/grammar", methods=['POST'])
def checkgrammer(id):

    note = db.session.get(Note,id)

    if note is None:
        return jsonify({"error": "Note not found"}), 404

    corrected_content, suggestions = check_grammar(note.content)

    note.corrected_content = corrected_content
    db.session.commit()

    return jsonify({
        "id": note.id,
        "original_content": note.content,
        "corrected_content": corrected_content,
        "grammar_suggestions": suggestions
    }),200

@notes_bp.route("/notes",methods=['GET'])
def list_all_notes():
    notes = Note.query.all()

    return jsonify([
        {
            "id": note.id,
            "title": note.title,
            "content": note.content,
            
        }
        for note in notes
    ]),200


@notes_bp.route("/notes/<int:id>/html",methods=['GET'])
def convert_markdown_to_html(id):
    note = db.session.get(Note,id)
    if note is None:
        return jsonify({"error": "Note not found"}), 404

    html_content= convert_to_markdown(note)
   
    return Response(html_content, mimetype="text/html")
    

if __name__=="__main__":
    notes_bp.run(debug=True)
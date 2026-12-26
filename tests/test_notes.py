import pytest
from models.note import Note
from configuration.dbconfiguration import db
from app import app
from pathlib import Path
from sqlalchemy.exc import SQLAlchemyError

@pytest.fixture
def client():
   #db connection
     
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///testnotes.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


    with app.app_context():
        db.create_all()

    yield app.test_client()

    with app.app_context():
        db.drop_all()
        db.session.close()


def test_markdown_file_upload(client):
    filepath = Path(__file__).resolve().parent.parent/"uploads"/"agricultureNotes.md"
   
    with open(filepath, "rb") as file:

        response=client.post(
            "/notes/upload",
             data={ "files": file},
             content_type = "multipart/form-data"
        )
    data = response.get_json()
    assert data["message"] == "Note saved successfully"
    assert response.status_code == 201

def test_empty_file_is_rejected(client):
    filepath = Path(__file__).resolve().parent.parent/"uploads"/"emptyNotes.md"
    with open(filepath, "rb") as file:
        response = client.post(
            "/notes/upload",
            data = {"files": file},
            content_type = "multipart/form-data"
        )

    data = response.get_json()
    assert response.status_code == 400
    assert data["error"] == "File cannot be empty"


    def test_upload_invalid_file_exension(client, tmp_path):
        filepath = tmp_path/"notes.txt"
        filepath.write_text("This is a test note")

        with open(filepath, "rb") as file:
            response = client.post(
                "/notes/upload",
                data = {"files": file},
                content_type = "multipart/form-data"
            )

            data = response.get_json()

            assert response.status_code == 400
            assert data["error"] == "Only markdown files are allowed"


def test_upload_database_failure(client, tmp_path, monkeypatch):
    filepath = tmp_path/"notes.md"
    filepath.write_text("Test note")

    def mock_commit():
        raise SQLAlchemyError("Database Failure")

    monkeypatch.setattr(db.session, "commit", mock_commit)

    with open(filepath, "rb") as file:
        response = client.post(
            "/notes/upload",
            data = {"files": file},
            content_type = "multipart/form-data"
        )

        data = response.get_json()

        assert response.status_code ==500
        assert data["error"] == "Database operation failed"



def test_grammar_check_note_not_found(client):
    response = client.post("/notes/999/grammar")

    data = response.get_json()

    assert response.status_code == 404
    assert data["error"] == "Note not found"


def test_grammar_check_existing_mode(client,monkeypatch):
    with app.app_context():
        note = Note(
            title = "Test Note",
            content = "I has a apple"
        )

        db.session.add(note)
        db.session.commit()

        note_id = note.id

        def mock_check_grammar(content):
            return "I have an apple", ["Corected 'has' to 'have'"]

        monkeypatch.setattr(
            "routes.notes.check_grammar",
            mock_check_grammar
        )

        response = client.post(f"/notes/{note_id}/grammar")

        data = response.get_json()
        assert response.status_code ==200
        assert data["original_content"] =="I has a apple"
        assert data["corrected_content"] == "I have an apple"




def test_convert_markdown_to_html(client):

    with app.app_context():
        note = Note(
            title = "Test Note",
            content = "# Hello World\n\nThis is **bold** text"
        )

        db.session.add(note)
        db.session.commit()


        note_id = note.id

    response = client.get(f"/notes/{note_id}/html")
    html_content = response.get_data(as_text= True)

    assert response.status_code == 200
    assert response.content_type == "text/html; charset=utf-8"

    assert "<h1>Hello World</h1>" in html_content
    assert "<strong>bold</strong>" in html_content

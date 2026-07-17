import io


def test_upload_list_get_delete_homework(client, test_child):
    files = {"files": ("hw.png", io.BytesIO(b"fake-image-bytes"), "image/png")}
    data = {"child_id": str(test_child.id)}
    res = client.post("/api/v1/homework/upload", data=data, files=files)
    assert res.status_code == 201
    homework_id = res.json()["id"]
    assert res.json()["status"] == "uploaded"

    res = client.get("/api/v1/homework", params={"child_id": str(test_child.id)})
    assert res.status_code == 200
    assert len(res.json()) == 1

    res = client.get(f"/api/v1/homework/{homework_id}")
    assert res.status_code == 200
    assert len(res.json()["files"]) == 1

    res = client.delete(f"/api/v1/homework/{homework_id}")
    assert res.status_code == 204

    res = client.get(f"/api/v1/homework/{homework_id}")
    assert res.status_code == 404


def test_upload_rejects_bad_mime_type(client, test_child):
    files = {"files": ("hw.exe", io.BytesIO(b"not-allowed"), "application/x-msdownload")}
    data = {"child_id": str(test_child.id)}
    res = client.post("/api/v1/homework/upload", data=data, files=files)
    assert res.status_code == 415


def test_upload_for_other_parents_child_is_rejected(client, db_session):
    import datetime

    from app.models.child import Child
    from app.models.parent import Parent
    from app.models.role import Role

    role = db_session.query(Role).filter_by(name="parent").first()
    other_parent = Parent(
        email="other@example.com", hashed_password="x", full_name="Other", role_id=role.id
    )
    db_session.add(other_parent)
    db_session.flush()
    other_child = Child(
        parent_id=other_parent.id, name="Not mine", date_of_birth=datetime.date(2016, 1, 1)
    )
    db_session.add(other_child)
    db_session.commit()

    files = {"files": ("hw.png", io.BytesIO(b"x"), "image/png")}
    data = {"child_id": str(other_child.id)}
    res = client.post("/api/v1/homework/upload", data=data, files=files)
    assert res.status_code == 404

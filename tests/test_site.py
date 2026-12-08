from html import unescape
from urllib.parse import urlsplit

import pytest
from fastapi.testclient import TestClient

from app import MENU, PAGES, app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_all_saved_pages_are_reachable_and_render_their_titles(client):
    assert len(PAGES) == 351
    for path, page in PAGES.items():
        response = client.get(path)
        assert response.status_code == 200, path
        assert page["title"] in unescape(response.text), path
        assert 'id="chat-panel"' in response.text, path


def test_local_links_and_main_navigation_refer_to_existing_pages():
    for page in PAGES.values():
        for link in page["links"]:
            if not link["external"]:
                assert urlsplit(link["href"]).path in PAGES, (page["path"], link)
    for links in MENU.values():
        for _, path in links:
            assert path in PAGES


def test_directory_assets_and_unknown_paths(client):
    directory = client.get('/__pages')
    assert directory.status_code == 200
    assert 'id="page-search"' in directory.text
    assert '/success-stories/iherb' in directory.text
    assert client.get('/prototype-static/site.css').status_code == 200
    assert client.get('/prototype-static/chat.js').status_code == 200
    assert client.get('/ai-transformation').status_code == 404
    assert client.get('/this-page-does-not-exist').status_code == 404


def test_archived_pages_show_original_content_and_keep_actions_local(client):
    home = client.get('/')
    assert 'Your lane to world-class tech talent' in home.text
    assert 'href="/staff-augmentation"' in home.text
    assert 'data-snapshot-disabled="true"' in home.text
    assert 'src="/prototype-static/snapshot.js"' in home.text
    assert 'src="/prototype-static/chat.js"' in home.text
    assert 'pipedrive.com/leadbooster' not in home.text
    assert '<iframe' not in home.text.lower()
    assert 'https://www.googletagmanager.com/gtm.js' not in home.text
    expertise = client.get('/expertise/web-development-expertise')
    assert 'Web App Development' in expertise.text
    assert 'href="/contact-us"' in expertise.text
    assert '/prototype-static/snapshot.css' in expertise.text

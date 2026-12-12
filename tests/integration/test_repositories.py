from datetime import datetime

from app.domain.enums import ContactRequestStatus, LegalDocumentCode, SocialNetwork
from app.models import ContactRequest, Post, Product, SocialLink
from tests.conftest import ADMIN_EMAIL


def test_user_lookup_by_email_is_case_insensitive(uow):
    user = uow.users.get_by_email(ADMIN_EMAIL.upper())
    assert user is not None
    assert user.role.code == "admin"


def test_contact_requests_filter_search_and_paginate(uow):
    for index in range(5):
        uow.contact_requests.add(
            ContactRequest(
                full_name=f"Lead {index}",
                email=f"lead{index}@example.com",
                message="Quiero automatizar",
                status=ContactRequestStatus.CONTACTED if index % 2 else ContactRequestStatus.NEW,
            )
        )
    uow.commit()

    new_items, new_total = uow.contact_requests.search(ContactRequestStatus.NEW, None, 1, 2)
    assert new_total == 3
    assert len(new_items) == 2
    assert all(item.status is ContactRequestStatus.NEW for item in new_items)

    found, total = uow.contact_requests.search(None, "lead4@", 1, 10)
    assert total == 1
    assert found[0].full_name == "Lead 4"


def test_posts_are_listed_newest_first_and_searchable_by_title_or_keywords(uow):
    author = uow.users.get_by_email(ADMIN_EMAIL)
    for title, keywords, created_at in [
        ("Old", "facturas", datetime(2025, 1, 1)),
        ("New", "", datetime(2026, 1, 1)),
        ("Middle", "ia", datetime(2025, 6, 1)),
    ]:
        uow.posts.add(
            Post(
                author=author,
                title=title,
                slug=title.lower(),
                body="<p>b</p>",
                keywords=keywords,
                created_at=created_at,
            )
        )
    uow.commit()

    items, total = uow.posts.search(None, 1, 10)
    assert total == 3
    assert [post.title for post in items] == ["New", "Middle", "Old"]

    by_keyword, _ = uow.posts.search("factur", 1, 10)
    assert [post.title for post in by_keyword] == ["Old"]


def test_social_links_are_ordered_and_unique_per_network(uow):
    uow.social_links.add(SocialLink(network=SocialNetwork.X, url="https://x.com/a", sort_order=2))
    uow.social_links.add(
        SocialLink(network=SocialNetwork.FACEBOOK, url="https://facebook.com/a", sort_order=1)
    )
    uow.commit()

    assert [link.network for link in uow.social_links.list_all()] == [
        SocialNetwork.FACEBOOK,
        SocialNetwork.X,
    ]
    assert uow.social_links.network_exists(SocialNetwork.X) is True
    assert uow.social_links.network_exists(SocialNetwork.TIKTOK) is False


def test_products_list_can_be_limited_to_published(uow):
    uow.products.add(Product(name="A", slug="a", tagline="t", description="d", is_published=True))
    uow.products.add(Product(name="B", slug="b", tagline="t", description="d", is_published=False))
    uow.commit()
    assert [p.slug for p in uow.products.list_all(only_published=True)] == ["a"]
    assert len(uow.products.list_all()) == 2


def test_legal_documents_are_seeded_and_found_by_code(uow):
    terms = uow.legal_documents.get_by_code(LegalDocumentCode.TERMS)
    assert terms is not None
    assert terms.title == "Términos y condiciones"
    assert {doc.code for doc in uow.legal_documents.list_all()} == set(LegalDocumentCode)

import re
from unittest.mock import AsyncMock

import pytest

from services import payment_service


@pytest.mark.asyncio
async def test_new_checkouts_send_distinct_paystack_compatible_references(monkeypatch):
    async def initialize(method, endpoint, *, payload):
        assert (method, endpoint) == ("POST", "/transaction/initialize")
        return {
            "authorization_url": "https://checkout.paystack.com/example",
            "reference": payload["reference"],
        }

    paystack_request = AsyncMock(side_effect=initialize)
    monkeypatch.setattr(payment_service, "PAYSTACK_SECRET_KEY", "sk_test_fixture")
    monkeypatch.setattr(payment_service, "_paystack_request", paystack_request)
    monkeypatch.setattr(payment_service, "_upsert_subscription_record", AsyncMock())

    attempts = [
        await payment_service.create_checkout_session(
            user_id="user_fixture", price_id="PLN_fixture", email="test@example.com"
        )
        for _ in range(2)
    ]
    sent = [call.kwargs["payload"] for call in paystack_request.await_args_list]
    references = [payload["reference"] for payload in sent]

    assert len(set(references)) == 2
    assert all(re.fullmatch(r"paystack-[0-9a-f]{32}", ref) for ref in references)
    assert [attempt.session_id for attempt in attempts] == references
    assert all(payload["metadata"]["user_id"] == "user_fixture" for payload in sent)


@pytest.mark.asyncio
async def test_checkout_keeps_its_reference_when_provider_omits_the_echo(monkeypatch):
    paystack_request = AsyncMock(
        return_value={"authorization_url": "https://checkout.paystack.com/example"}
    )
    monkeypatch.setattr(payment_service, "PAYSTACK_SECRET_KEY", "sk_test_fixture")
    monkeypatch.setattr(payment_service, "_paystack_request", paystack_request)
    monkeypatch.setattr(payment_service, "_upsert_subscription_record", AsyncMock())

    checkout = await payment_service.create_checkout_session(
        user_id="user_fixture", amount_kobo=1500, email="test@example.com"
    )

    payload = paystack_request.await_args.kwargs["payload"]
    assert checkout.session_id == payload["reference"]
    assert checkout.checkout_url == "https://checkout.paystack.com/example"

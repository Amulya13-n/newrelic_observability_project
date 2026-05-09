import json
import logging
import os
from typing import Any, Dict

from compute_mapper import get_app_for_instance, list_applications
from monitoring_gateway import MonitoringPolicyGateway

logger = logging.getLogger()
logger.setLevel(logging.INFO)

API_KEY = os.environ["NEW_RELIC_API_KEY"]
ACCOUNT_ID = int(os.environ["NEW_RELIC_ACCOUNT_ID"])


def process_instance_event(event: Dict[str, Any]) -> None:
    instance_id = event["detail"]["instance-id"]

    app_name = get_app_for_instance(instance_id)

    if not app_name:
        logger.info("skipping_instance_without_tag id=%s", instance_id)
        return

    gateway = MonitoringPolicyGateway(API_KEY)

    if gateway.has_policy(ACCOUNT_ID, app_name):
        logger.info("policy_already_exists name=%s", app_name)
        return

    gateway.create_policy(ACCOUNT_ID, app_name)
    logger.info("policy_created name=%s", app_name)


def run_inventory_check() -> None:
    # fallback reconciliation for missed events
    gateway = MonitoringPolicyGateway(API_KEY)

    apps = list_applications()

    for app in apps:
        if not gateway.has_policy(ACCOUNT_ID, app):
            gateway.create_policy(ACCOUNT_ID, app)
            logger.info("policy_created name=%s", app)


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    logger.info("event_payload=%s", json.dumps(event))

    if "source" not in event:
        run_inventory_check()
        return {"status": "reconciled"}

    process_instance_event(event)
    return {"status": "processed"}
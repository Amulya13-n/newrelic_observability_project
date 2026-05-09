from typing import List, Optional

import boto3

_ec2 = boto3.client("ec2")


def get_app_for_instance(instance_id: str) -> Optional[str]:
    response = _ec2.describe_instances(InstanceIds=[instance_id])

    for reservation in response.get("Reservations", []):
        for instance in reservation.get("Instances", []):
            for tag in instance.get("Tags", []):
                if tag["Key"] == "application":
                    return tag["Value"]

    return None


def list_applications() -> List[str]:
    paginator = _ec2.get_paginator("describe_instances")

    discovered = set()

    for page in paginator.paginate():
        for reservation in page.get("Reservations", []):
            for instance in reservation.get("Instances", []):
                for tag in instance.get("Tags", []):
                    if tag["Key"] == "application":
                        discovered.add(tag["Value"])

    return list(discovered)
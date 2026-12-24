from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any

from .models import EntityType, GraphNode


class EntityExtractor:
    """Extracts typed graph entities from raw skill findings."""

    def __init__(self):
        self._entity_cache: dict[str, GraphNode] = {}

    def extract_from_finding(
        self,
        finding_data: dict[str, Any],
        agent: str,
        skill: str,
    ) -> list[GraphNode]:
        entities = []
        ftype = finding_data.get("type", "")

        extractor_map = {
            "open_port": self._extract_port_entities,
            "service_banner": self._extract_service_entities,
            "dns_record": self._extract_dns_entities,
            "zone_transfer": self._extract_dns_entities,
            "http_method": self._extract_http_entities,
            "discovered_path": self._extract_web_entities,
            "ssl_info": self._extract_ssl_entities,
            "ssl_weak_protocol": self._extract_ssl_entities,
            "ssl_expiring": self._extract_ssl_entities,
            "ldap_anonymous_bind": self._extract_ldap_entities,
            "ldap_accessible": self._extract_ldap_entities,
            "kerberoastable_accounts": self._extract_ad_entities,
            "kerberoast_hashes": self._extract_ad_entities,
            "bloodhound_data": self._extract_ad_entities,
            "smb_share": self._extract_smb_entities,
            "smb_accessible": self._extract_smb_entities,
            "iam_users": self._extract_cloud_entities,
            "s3_buckets": self._extract_cloud_entities,
            "s3_no_public_access_block": self._extract_cloud_entities,
            "s3_public_policy": self._extract_cloud_entities,
        }

        extractor = extractor_map.get(ftype)
        if extractor:
            entities = extractor(finding_data, agent, skill)

        return entities

    def _make_node(
        self,
        entity_type: EntityType,
        label: str,
        properties: dict,
        agent: str,
        skill: str,
    ) -> GraphNode:
        node_id = self._generate_id(entity_type, label, properties)
        now = datetime.now(timezone.utc).isoformat()

        if node_id in self._entity_cache:
            node = self._entity_cache[node_id]
            node.properties.update(properties)
            node.last_seen = now
            return node

        node = GraphNode(
            id=node_id,
            entity_type=entity_type,
            label=label,
            properties=properties,
            source_agent=agent,
            source_skill=skill,
            first_seen=now,
            last_seen=now,
        )
        self._entity_cache[node_id] = node
        return node

    def _generate_id(
        self,
        entity_type: EntityType,
        label: str,
        properties: dict,
    ) -> str:
        key_parts = [entity_type.value, label]
        for k in sorted(properties.keys()):
            key_parts.append(f"{k}={properties[k]}")
        key = "|".join(key_parts)
        return hashlib.sha256(key.encode()).hexdigest()[:16]

    # ─── Extractors per finding type ───────────────────────────────

    def _extract_port_entities(self, data, agent, skill):
        host = data.get("host", "")
        port = data.get("port", 0)
        protocol = data.get("protocol", "tcp")
        service = data.get("service", "")
        product = data.get("product", "")
        version = data.get("version", "")

        host_node = self._make_node(
            EntityType.HOST,
            host,
            {"address": host},
            agent, skill,
        )

        port_node = self._make_node(
            EntityType.PORT,
            f"{host}:{port}/{protocol}",
            {
                "host": host,
                "port": port,
                "protocol": protocol,
            },
            agent, skill,
        )

        entities = [host_node, port_node]

        if service:
            svc_node = self._make_node(
                EntityType.SERVICE,
                f"{service} on {host}:{port}",
                {
                    "name": service,
                    "host": host,
                    "port": port,
                    "product": product,
                    "version": version,
                },
                agent, skill,
            )
            entities.append(svc_node)

        return entities

    def _extract_service_entities(self, data, agent, skill):
        host = data.get("host", "")
        port = data.get("port", 0)
        banner = data.get("banner", "")

        svc_node = self._make_node(
            EntityType.SERVICE,
            f"service:{host}:{port}",
            {
                "host": host,
                "port": port,
                "banner": banner,
            },
            agent, skill,
        )
        return [svc_node]

    def _extract_dns_entities(self, data, agent, skill):
        domain = data.get("domain", "")
        rtype = data.get("record_type", "")
        records = data.get("records", [])

        domain_node = self._make_node(
            EntityType.DOMAIN,
            domain,
            {"name": domain},
            agent, skill,
        )

        entities = [domain_node]

        for record in records:
            if rtype == "A":
                host_node = self._make_node(
                    EntityType.HOST,
                    record,
                    {"address": record, "source": "dns"},
                    agent, skill,
                )
                entities.append(host_node)

        return entities

    def _extract_http_entities(self, data, agent, skill):
        # HTTP method findings enrich existing host nodes
        return []

    def _extract_web_entities(self, data, agent, skill):
        url = data.get("url", "")
        status = data.get("status", 0)

        # Extract host from URL
        from urllib.parse import urlparse
        parsed = urlparse(url)
        host = parsed.hostname or url

        host_node = self._make_node(
            EntityType.HOST,
            host,
            {"address": host, "source": "web"},
            agent, skill,
        )
        return [host_node]

    def _extract_ssl_entities(self, data, agent, skill):
        host = data.get("host", "")
        port = data.get("port", 443)

        cert_info = data.get("certificate", {})
        cert_node = self._make_node(
            EntityType.CERTIFICATE,
            f"cert:{host}:{port}",
            {
                "host": host,
                "port": port,
                "tls_version": data.get("tls_version", ""),
                "cipher": data.get("cipher", ""),
                "not_after": cert_info.get("not_after", ""),
                "issuer": cert_info.get("issuer", {}),
            },
            agent, skill,
        )
        return [cert_node]

    def _extract_ldap_entities(self, data, agent, skill):
        target = data.get("target", "")
        host_node = self._make_node(
            EntityType.HOST,
            target,
            {"address": target, "service": "ldap"},
            agent, skill,
        )
        return [host_node]

    def _extract_ad_entities(self, data, agent, skill):
        domain = data.get("domain", "")
        entities = []

        if domain:
            domain_node = self._make_node(
                EntityType.DOMAIN,
                domain,
                {"name": domain, "source": "ad"},
                agent, skill,
            )
            entities.append(domain_node)

        accounts = data.get("accounts", [])
        for acct in accounts:
            user_node = self._make_node(
                EntityType.USER,
                acct,
                {"samaccountname": acct, "domain": domain},
                agent, skill,
            )
            entities.append(user_node)

        return entities

    def _extract_smb_entities(self, data, agent, skill):
        target = data.get("target", "")
        host_node = self._make_node(
            EntityType.HOST,
            target,
            {"address": target, "service": "smb"},
            agent, skill,
        )
        return [host_node]

    def _extract_cloud_entities(self, data, agent, skill):
        entities = []

        users = data.get("users", [])
        for user in users:
            user_node = self._make_node(
                EntityType.USER,
                user,
                {"name": user, "source": "cloud"},
                agent, skill,
            )
            entities.append(user_node)

        buckets = data.get("buckets", [])
        for bucket in buckets:
            bucket_node = self._make_node(
                EntityType.BUCKET,
                bucket,
                {"name": bucket},
                agent, skill,
            )
            entities.append(bucket_node)

        # s3_public_policy / s3_no_public_access_block carry a single
        # "bucket" string rather than a "buckets" list - without this, both
        # of the actual S3 vulnerability findings produce no graph node.
        bucket = data.get("bucket")
        if bucket:
            ftype = data.get("type", "")
            bucket_node = self._make_node(
                EntityType.BUCKET,
                bucket,
                {
                    "name": bucket,
                    "public_policy": ftype == "s3_public_policy",
                    "no_public_access_block": ftype == "s3_no_public_access_block",
                    "severity": data.get("severity", ""),
                },
                agent, skill,
            )
            entities.append(bucket_node)

        return entities

    def clear_cache(self):
        self._entity_cache.clear()
"""Validator command Linux. Tiap turunan memeriksa satu cara menjawab yang benar."""
from __future__ import annotations

import re
from abc import ABC, abstractmethod
from typing import List


def normalize(command: str) -> str:
    """Hapus sudo di depan, buang tanda kutip, rapikan spasi."""
    c = re.sub(r"\s+", " ", command.strip())
    c = re.sub(r"^sudo ", "", c)
    return re.sub(r"[\"']", "", c)


class CommandValidator(ABC):
    @abstractmethod
    def matches(self, command: str, ip: str) -> bool:
        """`command` sudah dinormalisasi."""


class ExactValidator(CommandValidator):
    def __init__(self, value: str):
        self._value = value

    def matches(self, command, ip):
        return command == self._value.replace("{ip}", ip)


class RegexValidator(CommandValidator):
    def __init__(self, pattern: str):
        self._re = re.compile(pattern)

    def matches(self, command, ip):
        return self._re.search(command) is not None


class PrefixValidator(CommandValidator):
    def __init__(self, prefix: str):
        self._prefix = prefix

    def matches(self, command, ip):
        return command.startswith(self._prefix.replace("{ip}", ip))


class ContainsValidator(CommandValidator):
    def __init__(self, part: str):
        self._part = part

    def matches(self, command, ip):
        return self._part.replace("{ip}", ip) in command


class AnyOfValidator(CommandValidator):
    def __init__(self, items: List[CommandValidator]):
        self._items = items

    def matches(self, command, ip):
        return any(v.matches(command, ip) for v in self._items)


class AllOfValidator(CommandValidator):
    def __init__(self, items: List[CommandValidator]):
        self._items = items

    def matches(self, command, ip):
        return all(v.matches(command, ip) for v in self._items)


class BlockIpValidator(CommandValidator):
    """Memblokir IP lewat iptables (-A/-I INPUT ... -j DROP) atau ufw deny from."""

    _ipt = re.compile(r"^iptables -[AI] INPUT -s ")
    _ufw = re.compile(r"^ufw deny from ")

    def matches(self, command, ip):
        ok = (self._ipt.search(command) and command.endswith("-j DROP")) or self._ufw.search(command)
        return bool(ok) and any(t in (ip, ip + "/32") for t in command.split(" "))


def build_validator(spec: dict) -> CommandValidator:
    """Bangun validator dari spesifikasi JSON."""
    kind = spec["type"]
    if kind == "exact":
        return ExactValidator(spec["value"])
    if kind == "regex":
        return RegexValidator(spec["value"])
    if kind == "prefix":
        return PrefixValidator(spec["value"])
    if kind == "contains":
        return ContainsValidator(spec["value"])
    if kind == "any":
        return AnyOfValidator([build_validator(s) for s in spec["items"]])
    if kind == "all":
        return AllOfValidator([build_validator(s) for s in spec["items"]])
    if kind == "block_ip":
        return BlockIpValidator()
    raise ValueError(f"jenis validator tidak dikenal: {kind}")

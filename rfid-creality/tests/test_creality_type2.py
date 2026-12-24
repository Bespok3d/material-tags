"""Regression tests for Creality's unencrypted Type 2 tag.

The records are the ones read off factory spools, whose labels say Hyper PLA White and Hyper PLA
Starlit Indigo, 1 kg. The UIDs are made up. Before 0.3.0 nothing in the plugin looked at these tags.
"""
import pytest
from creality import creality_type2, filament_protocol
from creality.rfid_tag_creality import CrealityType2Parser, RfidTagCreality

SPOOL_UID = [0x1D, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06]
UID_AND_CAPABILITY_PAGES = "1D010296 03040506 04C20000 E1101E00"
WHITE_RECORD = "B2725120 00010100 10FFFFFF 03220429 97000000"
INDIGO_RECORD = "81226120 00010100 100E4174 03220714 78000000"
PAGES_AFTER_RECORD = "00000000 " * 10
# The reader asks four pages at a time; the chip has 19 and answers the 20th with page 0 again.
WRAPPED_PAGE = "1D010296"

OTHER_BRAND_RECORDS = {
    "ndef message": "0103A00C 34030FD1 010B5502 656C6567 6F6F2E63",
    "tigertag": "5BF59264 FFFFFFFF 96EA6800 0238C350 00A3E0FF",
    "anycubic": "7B006500 41485042 4B2D3130 32000000 00000000",
    "blank": "00000000 00000000 00000000 00000000 00000000",
}


def spool_pages(record: str) -> bytes:
    return bytes.fromhex(
        f"{UID_AND_CAPABILITY_PAGES} {record} {PAGES_AFTER_RECORD}{WRAPPED_PAGE}")


def decode_spool(record: str) -> dict:
    status, filament = CrealityType2Parser().to_filament_protocol(spool_pages(record))
    assert status == filament_protocol.FILAMENT_PROTO_OK
    return filament


@pytest.mark.parametrize(
    ("record", "label_color"), [(WHITE_RECORD, 0xFFFFFF), (INDIGO_RECORD, 0x0E4174)])
def test_a_factory_spool_reads_as_its_label_says(record: str, label_color: int) -> None:
    filament = decode_spool(record)
    assert filament["VENDOR"] == "Creality"
    assert filament["MAIN_TYPE"] == "PLA"
    assert filament["SKU"] == "01001"
    assert filament["RGB_1"] == label_color
    assert filament["WEIGHT"] == 1000
    assert filament["DIAMETER"] == 175


def test_the_spool_is_identified_by_the_tag_uid() -> None:
    assert decode_spool(WHITE_RECORD)["CARD_UID"] == SPOOL_UID


def test_the_shared_empty_filament_record_is_left_alone() -> None:
    decode_spool(WHITE_RECORD)
    assert filament_protocol.FILAMENT_INFO_STRUCT["VENDOR"] == "NONE"


@pytest.mark.parametrize("record", OTHER_BRAND_RECORDS.values(), ids=OTHER_BRAND_RECORDS)
def test_a_tag_of_another_brand_is_declined(record: str) -> None:
    refused = (filament_protocol.FILAMENT_PROTO_ERR, None)
    assert CrealityType2Parser().to_filament_protocol(spool_pages(record)) == refused


@pytest.mark.parametrize("page_count", [0, 1, 4, 8])
def test_a_read_that_stopped_early_is_declined(page_count: int) -> None:
    pages = spool_pages(WHITE_RECORD)[:page_count * creality_type2.BYTES_PER_PAGE]
    refused = (filament_protocol.FILAMENT_PROTO_ERR, None)
    assert CrealityType2Parser().to_filament_protocol(pages) == refused


def test_a_failed_read_is_declined() -> None:
    refused = (filament_protocol.FILAMENT_PROTO_ERR, None)
    assert CrealityType2Parser().to_filament_protocol(None) == refused


class RecordingHub:
    def __init__(self) -> None:
        self.payload_parsers: list[object] = []

    def register_hw_reader(self, reader: object) -> None:
        """The encrypted tag's reader; its own tests cover it."""

    def register_payload_parser(self, parser: object) -> None:
        self.payload_parsers.append(parser)


class PrinterWithHub:
    def __init__(self, hub: RecordingHub) -> None:
        self.hub = hub

    def register_event_handler(self, event: str, handler: object) -> None:
        self.ready_handler = handler

    def lookup_object(self, name: str, default: object = None) -> object:
        return self.hub if name == "bespok3d_rfid" else default


class ConfigWithoutKeys:
    def __init__(self, printer: PrinterWithHub) -> None:
        self.printer = printer

    def get_printer(self) -> PrinterWithHub:
        return self.printer

    def get(self, option: str, default: str) -> str:
        return default


def test_the_unencrypted_tag_is_read_with_no_keys_configured() -> None:
    printer = PrinterWithHub(RecordingHub())
    RfidTagCreality(ConfigWithoutKeys(printer))
    printer.ready_handler()
    assert [type(parser) for parser in printer.hub.payload_parsers] == [CrealityType2Parser]

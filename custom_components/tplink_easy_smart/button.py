"""Support for buttons."""

from dataclasses import dataclass, field
import logging
from typing import Final

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .helpers import (
    generate_entity_id,
    generate_entity_name,
    generate_entity_unique_id,
    get_coordinator,
)
from .update_coordinator import TpLinkDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

_FUNCTION_DISPLAYED_NAME_REBOOT: Final = "Reboot"
_FUNCTION_UID_REBOOT: Final = "reboot"

ENTITY_DOMAIN: Final = "button"


@dataclass
class TpLinkButtonEntityDescription(ButtonEntityDescription):
    """A class that describes button entities."""

    function_name: str | None = None
    function_uid: str | None = None
    device_name: str | None = None
    name: str | None = field(init=False)

    def __post_init__(self):
        self.name = generate_entity_name(self.function_name, self.device_name)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up buttons for TP-Link component."""
    coordinator: TpLinkDataUpdateCoordinator = get_coordinator(hass, config_entry)

    async_add_entities(
        [
            TpLinkRebootButton(
                coordinator,
                TpLinkButtonEntityDescription(
                    key="reboot",
                    icon="mdi:restart",
                    device_name=coordinator.get_switch_info().name,
                    function_uid=_FUNCTION_UID_REBOOT,
                    function_name=_FUNCTION_DISPLAYED_NAME_REBOOT,
                ),
            )
        ]
    )


class TpLinkButton(CoordinatorEntity[TpLinkDataUpdateCoordinator], ButtonEntity):
    """Base TP-Link button."""

    entity_description: TpLinkButtonEntityDescription

    def __init__(
        self,
        coordinator: TpLinkDataUpdateCoordinator,
        description: TpLinkButtonEntityDescription,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_device_info = coordinator.get_device_info()
        self._attr_unique_id = generate_entity_unique_id(
            coordinator, description.function_uid
        )
        self.entity_id = generate_entity_id(
            coordinator, ENTITY_DOMAIN, description.function_name
        )

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        return self.coordinator.get_switch_info() is not None


class TpLinkRebootButton(TpLinkButton):
    """Button entity to reboot the switch."""

    async def async_press(self) -> None:
        """Handle button press."""
        _LOGGER.debug("Reboot button pressed")
        await self.coordinator.async_reboot()

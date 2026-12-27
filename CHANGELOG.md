# Changelog

All notable changes to this project are documented in this file. Versions follow
[Semantic Versioning](https://semver.org/).

## [1.3.0] - 2026-12-27

### Added

- Translations for Danish, Dutch, French, Italian, Norwegian, Polish, Portuguese
  (Portugal and Brazil), Spanish and Swedish.

### Fixed

- Temperatures were far too low when the thermometer was set to Fahrenheit. The
  device always sends Celsius, so the conversion added in 1.2.0 was wrong and has
  been removed.
- Ambient sensors show *unknown* instead of 0 °C while they are unplugged. A true
  reading of exactly 0 °C is also shown as *unknown*, because the device sends the
  same value for both.

## [1.2.0] - 2026-12-27

### Fixed

- Ambient temperatures A and B were swapped
  ([#2](https://github.com/RookieIVG/ha-ooni/issues/2)). Entity IDs stay the same,
  so **history recorded before this version is stored under the other sensor**.
  Check automations that use only one of the two.
- Sensors without a valid reading show *unknown* instead of a bogus value such as
  31868 °C.
- Readings are converted to Celsius when the thermometer is set to Fahrenheit.
- Reloading the integration while it was connecting could leave the Bluetooth
  connection open and block reconnecting.
- Existing entries without a unique ID are no longer discovered again.
- Restored the correct name and zip download in the HACS metadata.

### Changed

- Connecting no longer delays Home Assistant startup.

### Development

- Added tests for the Bluetooth backend and run them in CI.
- Removed the duplicate HACS and hassfest workflows.

## [1.1.2] - 2026-06-03

### Added

- Connection check during setup that explains why the device is unreachable.
- Cooldown between reconnect attempts, with a longer wait when a Bluetooth proxy
  has no free connection slots.

## [1.1.1] - 2026-06-03

### Added

- Releases include an installable zip file.

## [1.1.0] - 2026-06-03

### Added

- English and German translations.

### Changed

- The Bluetooth backend is bundled with the integration.

### Fixed

- The connection sensor reports a lost connection, and measurements become
  unavailable instead of keeping their last value
  ([#1](https://github.com/RookieIVG/ha-ooni/issues/1)).

## [1.0.1] - 2026-02-05

- No code changes; same commit as 1.0.0.

## [1.0.0] - 2026-01-20

- Initial release.

[1.3.0]: https://github.com/RookieIVG/ha-ooni/compare/1.2.0...1.3.0
[1.2.0]: https://github.com/RookieIVG/ha-ooni/compare/1.1.2...1.2.0
[1.1.2]: https://github.com/RookieIVG/ha-ooni/compare/1.1.1...1.1.2
[1.1.1]: https://github.com/RookieIVG/ha-ooni/compare/1.1.0...1.1.1
[1.1.0]: https://github.com/RookieIVG/ha-ooni/compare/1.0.1...1.1.0
[1.0.1]: https://github.com/RookieIVG/ha-ooni/compare/1.0.0...1.0.1
[1.0.0]: https://github.com/RookieIVG/ha-ooni/releases/tag/1.0.0

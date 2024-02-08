{ pkgs }: {
  deps = [
    pkgs.zoneinfo.available_timezones()
  ];
}
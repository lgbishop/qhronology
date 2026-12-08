let
  pkgs-system = import <nixpkgs> {};
  pkgs-pinned = import (fetchTarball "https://github.com/NixOS/nixpkgs/archive/e7b418dbc5dc11d38d0578115b5d07bbd0fb4831.tar.gz") {};  # 26.11

in pkgs-pinned.mkShell {
  packages = [
    (pkgs-pinned.python3.withPackages (python-pkgs: with python-pkgs; [
      sympy
      numpy
      scipy
      ipython
    ]))
    pkgs-system.vscodium
  ];
}

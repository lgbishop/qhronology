let
  # Pin to a specific nixpkgs commit for reproducibility
  # Simply change the hash in the URL to switch versions
  # pkgs = import (fetchTarball "https://github.com/NixOS/nixpkgs/archive/2343bbb58f99267223bc2aac4fc9ea301a155a16.tar.gz") {};
  pkgs = import (fetchTarball "https://github.com/NixOS/nixpkgs/archive/e7b418dbc5dc11d38d0578115b5d07bbd0fb4831.tar.gz") {};  # 26.11

  python = pkgs.python3.override {
    packageOverrides = self: super: {
      sphinx = super.sphinx.overrideAttrs (old: rec {
        version = "9.3.0";
        patches = [ ];
        src = pkgs.fetchFromGitHub {
          owner = "sphinx-doc";
          repo = "sphinx";
          rev = "456bf308c6fdf530a7f3e03098462470381bca93";
          hash = "sha256-zRSItKW2vNqHObhxhGBnZ2qz9KUqzdoeSniqlmxx8tQ=";
        };
      });
    };
  };

  pythonEnv = python.withPackages (ps: [
    ps.pillow
    ps.sphinx
    ps.pydata-sphinx-theme
    # ps.sphinx-sitemap
    ps.sphinx-design
    ps.sphinx-togglebutton
    ps.sphinx-copybutton
    ps.sphinxcontrib-bibtex
    ps.pybtex
    ps.myst-parser
    ps.sphinx-autoapi
    # ps.sphinx-autodoc-typehints
    # ps.sphinxcontrib-katex # MathJax (v3) is better for now

    # For doctest
    ps.sympy
    ps.numpy
  ]);

in pkgs.mkShell {
  packages = [
    pythonEnv
    pkgs.pdftk # Command-line tool for working with PDFs
    pkgs.exiftool # Tool to read, write and edit EXIF meta information
    pkgs.texliveFull # Pin this due to build issues with latest LaTeX.
  ];

  shellHook = ''
    unset SOURCE_DATE_EPOCH
    # bash build-latex.sh
    # bash build-html.sh
  '';
}

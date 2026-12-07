with import <nixpkgs> {};

mkShell {
  buildInputs = [
    nodejs_26
  ];

  shellHook = ''
    # npm pack @mathjax/mathjax-newcm-font
    # npm pack @mathjax/mathjax-modern-font
    npm pack @mathjax/mathjax-tex-font
  '';
}

{
  description = "Python development template";

  inputs = {
    utils.url = "github:numtide/flake-utils";
  };

  outputs =
    {
      self,
      nixpkgs,
      utils,
      ...
    }:
    utils.lib.eachDefaultSystem (
      system:
      let
        pkgs = import nixpkgs { inherit system; };
        pythonPkgs = pkgs.python3Packages;
        djlsp = pythonPkgs.buildPythonPackage rec {
          pname = "django_template_lsp";
          version = "1.2.0";
          pyproject = true;
          build-system = with pythonPkgs; [
            setuptools
          ];
          dependencies = with pythonPkgs; [
            pygls
            jedi
          ];

          src = pkgs.fetchPypi {
            inherit pname version;
            hash = "sha256-ivBsbZLTOdIKKGdNdeZ8M5rsFemX4UKbmIB+dwGG6R8=";
          };
        };
      in
      {
        devShells.default = pkgs.mkShell {
          buildInputs = with pkgs; [
            sqlite
            superhtml
            vscode-langservers-extracted
            postgresql
            (with pythonPkgs; [
              # Python dependencies
              djlsp
              python
              ruff
              python-lsp-server
              jedi-language-server
              black
              django
              boto3
              django-allauth
              gunicorn
              pyjwt
              requests
              cryptography
              psycopg2
              python-dotenv
              django-storages
              pillow
            ])
          ];
          shellHook = ''
            python --version
          '';

        };
      }
    );
}

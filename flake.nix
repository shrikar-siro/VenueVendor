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
      in
      {
        devShells.default = pkgs.mkShell {
          buildInputs =
            with pythonPkgs;
            [
              # Python dependencies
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
            ]
            ++ [ pkgs.postgresql ];
          shellHook = ''
            python --version
          '';

        };
      }
    );
}

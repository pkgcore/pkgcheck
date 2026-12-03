import os
from os.path import join as pjoin

from pkgcheck import sources

from . import misc


class TestProfilesRepoSource:
    def test_removed_files(self, tool, repo, tmp_path):
        repo.create_profiles([misc.Profile("default", "amd64")])
        with open(pjoin(repo.location, "profiles", "default", "package.use"), "w") as f:
            f.write("cat/pkg foo\n")
        options, _ = tool.parse_args(
            ["scan", "--cache-dir", str(tmp_path), "--repo", repo.location]
        )
        source = sources.ProfilesRepoSource(options)
        removed = "profiles/default/make.defaults"
        os.remove(pjoin(repo.location, removed))

        profiles = list(source.itermatch({removed, "profiles/default/package.use"}))
        assert [p.files for p in profiles] == [{"package.use"}]
        assert not list(source.itermatch({removed}))

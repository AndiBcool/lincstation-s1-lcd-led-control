# Release checklist

- [x] Real device serial absent from public example files
- [x] Runtime BIOS serial detection preserved
- [x] Python syntax and shell syntax checked (automatically by GitHub Actions)
- [x] Installer refuses to replace a running installation
- [x] Installation order clarified
- [x] Vendor binaries excluded
- [ ] Verify physical slot mappings on another S1
- [ ] Test fresh Debian 12 / OMV installation end-to-end
- [x] License selected for community-written code (GPL-3.0)
- [ ] Verify permission before redistributing any vendor executables
- [ ] Test recovery and uninstall on a disposable installation

- [ ] Test ZIP → ISO → serialtest extraction against the real official S1 package
- [ ] Check installer on a clean machine with a large recovery ZIP (disk space and dependencies)

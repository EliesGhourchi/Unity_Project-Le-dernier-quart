using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class CrashBateau : MonoBehaviour
{
    [SerializeField] private GameObject bateauAuLoin;
    [SerializeField] private GameObject crash;
    [SerializeField] private GameObject eclair;
    [Header("Tonnerre")]
    [SerializeField] private AudioSource sourceTonnerre;
    [SerializeField] private AudioClip sonsTonnerre;
    [Header("Crash")]
    [SerializeField] private AudioSource sourceCrash;
    [SerializeField] private AudioClip sonsCrash;
    [Header("Horn")]
    [SerializeField] private AudioSource sourceHorn;
    [SerializeField] private AudioClip sonsHorn;



    [SerializeField] private bool dejaFait=false;



    [ContextMenu("Declencher")]
    public void Declencher()
    {
        if (dejaFait)
        {
            return;
        }
        dejaFait = true;

        StartCoroutine(Crash());
    }

    public IEnumerator Crash()
    {   
        sourceHorn.transform.position = bateauAuLoin.transform.position;
        sourceHorn.PlayOneShot(sonsHorn);
        yield return new WaitForSeconds(5.0f);
        
        eclair.SetActive(true);
        bateauAuLoin.SetActive(false);
        crash.SetActive(true);
        yield return new WaitForSeconds(0.15f);

        eclair.SetActive(false);
        yield return new WaitForSeconds(0.1f);

        eclair.SetActive(true);
        yield return new WaitForSeconds(0.2f);

        eclair.SetActive(false);
        yield return new WaitForSeconds(0.4f);
        sourceTonnerre.transform.position = eclair.transform.position;
        sourceTonnerre.PlayOneShot(sonsTonnerre);
        yield return new WaitForSeconds(0.5f);
        sourceCrash.PlayOneShot(sonsCrash);
        
    }

}
